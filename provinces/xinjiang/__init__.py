"""新疆维吾尔自治区插件（Phase 21）。

数据现状：
- 院校投档线（school）：页面内嵌图片格式，通过 OCR（PaddleOCR/RapidOCR）解析
- 一分一段表（rank）：新疆教育考试院不公开发布，不可用
- 省控线（control）：文字公告，可尝试解析

图片表格列：院校代号 | 院校名称 | 计划数 | 投档人数 | 最高投档分 | 总分 | 语文 | 综合 | 数学 | 平均投档分
"""

from __future__ import annotations

from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from crawlers.http_crawler import HttpProvinceCrawler
from importers.file_import import UnsupportedImportFormatError
from importers.pipeline import run_excel_pipeline, run_pdf_pipeline, run_parsed_pipeline
from parsers.parse_image_table import is_image_table_file, parse_image_table
from provinces.base import ProvincePlugin
from provinces.xinjiang import config


def _is_xinjiang_detail_url(url: str) -> bool:
    """新疆考试院 CMS 详情页：/c/YYYY-MM-DD/ID.shtml"""
    path = urlparse(url).path.lower()
    return "/c/" in path and path.endswith(".shtml")


class XinjiangPlugin(ProvincePlugin):
    province_name = config.PROVINCE_NAME
    province_slug = config.PROVINCE_SLUG
    supported_years = config.SUPPORTED_YEARS
    subject_mode = config.SUBJECT_MODE
    discovery_keywords = config.DISCOVERY_KEYWORDS
    status = config.STATUS
    supported_data_types = config.SUPPORTED_DATA_TYPES
    index_urls = config.INDEX_URLS
    source_site_base_url = config.SOURCE_SITE_BASE_URL
    discovery_strategy = config.DISCOVERY_STRATEGY
    seed_announcements = config.SEED_ANNOUNCEMENTS
    default_subject_type = config.DEFAULT_SUBJECT_TYPE
    is_detail_page_url = staticmethod(_is_xinjiang_detail_url)

    def discover(
        self,
        years: list[int],
        data_type: str | None = None,
        keyword: str | None = None,
        max_pages: int = 5,
    ) -> dict[int, list[dict[str, Any]]]:
        from crawlers.generic_discovery import discover_via_plugin

        return discover_via_plugin(self, years, data_type, keyword, max_pages)

    def parse_school(
        self,
        file_path: str | Path,
        *,
        year: int | None = None,
        province: str | None = None,
        subject_type: str | None = None,
        admission_category: str | None = None,
        batch: str | None = None,
        sheet_name: str | int = 0,
    ):
        path = Path(file_path)
        prov = province or self.province_name

        # ── 图片表格 → OCR 解析 ──────────────────────────────────
        if is_image_table_file(path):
            import logging

            _logger = logging.getLogger(__name__)
            result = parse_image_table(
                path,
                data_type="school",
                province=prov,
                year=year or 0,
                subject_type=subject_type or self.default_subject_type,
                batch=batch,
                page_title=None,
                subject_mode=self.subject_mode,
            )
            if result.status == "parsed" and not result.df.empty:
                from importers.pipeline import PipelineResult
                from normalizers import normalize_dataframe
                from validators.validate import validate_dataframe

                _logger.info(
                    "OCR 解析成功 [%s]: %d 行, engine=%s",
                    path.name,
                    len(result.df),
                    result.parser_used,
                )
                normalized = normalize_dataframe(
                    result.df,
                    data_type="school",
                    year=year,
                    province=prov,
                    subject_type=subject_type or self.default_subject_type,
                    subject_mode=self.subject_mode,
                )
                validation = validate_dataframe(normalized, "school")
                return PipelineResult(
                    parsed_df=result.df,
                    normalized_df=normalized,
                    validation=validation,
                    source_path=path,
                )
            if result.status in ("ocr_not_installed", "rapidocr_not_installed"):
                raise UnsupportedImportFormatError(
                    f"OCR 引擎未安装（{result.status}），无法解析图片投档表。"
                    f" 安装 PaddleOCR: pip install paddleocr"
                )
            raise UnsupportedImportFormatError(
                f"图片 OCR 解析失败 [{result.status}]: {result.message}"
            )

        # ── PDF / Excel 文件 ─────────────────────────────────────
        if path.suffix.lower() == ".pdf":
            try:
                return run_pdf_pipeline(
                    path,
                    data_type="school",
                    year=year,
                    province=prov,
                    subject_type_hint=subject_type or self.default_subject_type,
                    subject_mode=self.subject_mode,
                )
            except ValueError as exc:
                raise UnsupportedImportFormatError(str(exc)) from exc
        parsed = run_excel_pipeline(
            path,
            data_type="school",
            year=year,
            province=prov,
            sheet_name=sheet_name,
            subject_type_hint=subject_type or self.default_subject_type,
            subject_mode=self.subject_mode,
        )
        if admission_category or batch:
            return run_parsed_pipeline(
                parsed.parsed_df,
                data_type="school",
                year=year,
                province=prov,
                subject_type=subject_type or self.default_subject_type,
                source_path=path,
                admission_category=admission_category,
                batch=batch,
                subject_mode=self.subject_mode,
            )
        return parsed

    def parse_rank(
        self,
        file_path: str | Path,
        *,
        year: int | None = None,
        province: str | None = None,
        subject_type: str | None = None,
        sheet_name: str | int = 0,
    ):
        raise NotImplementedError(
            f"{self.province_name} 教育考试院不公开发布一分一段表，rank 数据不可用"
        )

    def parse_control(
        self,
        file_path: str | Path,
        *,
        year: int | None = None,
        province: str | None = None,
        subject_type: str | None = None,
        sheet_name: str | int = 0,
    ):
        path = Path(file_path)
        prov = province or self.province_name
        if path.suffix.lower() == ".pdf":
            try:
                return run_pdf_pipeline(
                    path,
                    data_type="control",
                    year=year,
                    province=prov,
                    subject_type_hint=subject_type or self.default_subject_type,
                    subject_mode=self.subject_mode,
                )
            except ValueError as exc:
                raise UnsupportedImportFormatError(str(exc)) from exc
        return run_excel_pipeline(
            path,
            data_type="control",
            year=year,
            province=prov,
            sheet_name=sheet_name,
            subject_type_hint=subject_type or self.default_subject_type,
            subject_mode=self.subject_mode,
        )

    def get_crawler(self) -> HttpProvinceCrawler:
        return HttpProvinceCrawler(
            province=self.province_name,
            base_url=self.source_site_base_url,
        )


__all__ = ["XinjiangPlugin"]
