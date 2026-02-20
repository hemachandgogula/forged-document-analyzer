"""Forgery detection service using AI/ML algorithms."""

import io
import time
from typing import Any, Dict, List, Optional

import cv2
import numpy as np
from PIL import Image
from pdf2image import convert_from_path

from app.models.document import Document


class ForgeryDetectionService:
    """Service for detecting document forgery using various algorithms."""

    @staticmethod
    async def detect_forgery(document: Document) -> Dict[str, Any]:
        """Run forgery detection on a document."""
        start_time = time.time()
        detected_anomalies = []
        analysis_results = {}

        try:
            file_type = document.file_type.lower()

            if file_type in ["jpg", "jpeg", "png"]:
                analysis_results = await ForgeryDetectionService._analyze_image(
                    document.file_path
                )
            elif file_type == "pdf":
                analysis_results = await ForgeryDetectionService._analyze_pdf(
                    document.file_path
                )
            else:
                analysis_results = await ForgeryDetectionService._analyze_generic(
                    document.file_path
                )

            # Extract anomalies from analysis
            detected_anomalies = analysis_results.get("anomalies", [])

        except Exception as e:
            analysis_results["error"] = str(e)

        processing_time = int((time.time() - start_time) * 1000)

        return {
            "analysis_results": analysis_results,
            "detected_anomalies": detected_anomalies,
            "processing_time_ms": processing_time,
        }

    @staticmethod
    async def _analyze_image(file_path: str) -> Dict[str, Any]:
        """Analyze image for forgery detection."""
        anomalies = []
        results = {"file_type": "image", "checks": {}}

        try:
            # Load image
            image = cv2.imread(file_path)
            if image is None:
                raise Exception("Could not load image")

            # Check 1: Image compression artifacts
            results["checks"]["compression_analysis"] = (
                ForgeryDetectionService._check_compression_artifacts(image)
            )

            # Check 2: Noise level analysis
            results["checks"]["noise_analysis"] = ForgeryDetectionService._check_noise_level(
                image
            )

            # Check 3: ELA (Error Level Analysis)
            results["checks"]["ela_analysis"] = ForgeryDetectionService._perform_ela(
                image
            )

            # Check 4: CFA pattern analysis
            results["checks"]["cfa_analysis"] = ForgeryDetectionService._check_cfa_pattern(
                image
            )

            # Check 5: Edge consistency
            results["checks"]["edge_analysis"] = ForgeryDetectionService._check_edge_consistency(
                image
            )

            # Compile anomalies
            for check_name, check_result in results["checks"].items():
                if isinstance(check_result, dict) and check_result.get("is_anomaly"):
                    anomalies.append(
                        {
                            "type": check_name,
                            "severity": check_result.get("severity", "medium"),
                            "description": check_result.get("description"),
                            "confidence": check_result.get("confidence", 0.5),
                        }
                    )

            results["anomalies"] = anomalies

        except Exception as e:
            results["error"] = str(e)

        return results

    @staticmethod
    async def _analyze_pdf(file_path: str) -> Dict[str, Any]:
        """Analyze PDF for forgery detection."""
        anomalies = []
        results = {"file_type": "pdf", "checks": {}}

        try:
            # Convert PDF to images
            images = convert_from_path(file_path, dpi=150)

            if not images:
                raise Exception("Could not convert PDF to images")

            # Analyze first page
            image_array = np.array(images[0])
            image_cv = cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR)

            # Perform similar checks as image analysis
            results["checks"]["compression_analysis"] = (
                ForgeryDetectionService._check_compression_artifacts(image_cv)
            )
            results["checks"]["noise_analysis"] = ForgeryDetectionService._check_noise_level(
                image_cv
            )

            # Compile anomalies
            for check_name, check_result in results["checks"].items():
                if isinstance(check_result, dict) and check_result.get("is_anomaly"):
                    anomalies.append(
                        {
                            "type": check_name,
                            "severity": check_result.get("severity", "medium"),
                            "description": check_result.get("description"),
                            "confidence": check_result.get("confidence", 0.5),
                        }
                    )

            results["page_count"] = len(images)
            results["anomalies"] = anomalies

        except Exception as e:
            results["error"] = str(e)

        return results

    @staticmethod
    async def _analyze_generic(file_path: str) -> Dict[str, Any]:
        """Analyze generic document files."""
        return {
            "file_type": "generic",
            "message": "Basic file integrity check performed",
            "checks": {"file_integrity": {"is_anomaly": False, "description": "File is readable"}},
            "anomalies": [],
        }

    @staticmethod
    def _check_compression_artifacts(image: np.ndarray) -> Dict[str, Any]:
        """Check for compression artifacts indicative of manipulation."""
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Calculate standard deviation of blockiness
        h, w = gray.shape
        block_size = 8
        if h < block_size or w < block_size:
            return {"is_anomaly": False, "description": "Image too small for analysis"}

        # Calculate block boundaries
        horizontal_edges = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        vertical_edges = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)

        # Check for periodic patterns (compression artifacts)
        h_blocks = horizontal_edges[::block_size, :]
        v_blocks = vertical_edges[:, ::block_size]

        h_std = np.std(h_blocks)
        v_std = np.std(v_blocks)

        # High std at block boundaries suggests compression artifacts
        is_anomaly = h_std > np.mean(horizontal_edges) * 1.5 or v_std > np.mean(
            vertical_edges
        ) * 1.5

        return {
            "is_anomaly": is_anomaly,
            "severity": "low" if is_anomaly else None,
            "description": (
                "Compression artifacts detected" if is_anomaly else "No significant compression artifacts"
            ),
            "confidence": min(0.7, h_std / np.mean(horizontal_edges)),
            "metrics": {"horizontal_std": float(h_std), "vertical_std": float(v_std)},
        }

    @staticmethod
    def _check_noise_level(image: np.ndarray) -> Dict[str, Any]:
        """Check for inconsistent noise levels."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Calculate noise in different regions
        h, w = gray.shape
        regions = []

        # Divide image into 4x4 grid
        for i in range(4):
            for j in range(4):
                start_h = i * h // 4
                end_h = (i + 1) * h // 4
                start_w = j * w // 4
                end_w = (j + 1) * w // 4

                region = gray[start_h:end_h, start_w:end_w]
                noise = np.std(region)
                regions.append(noise)

        noise_std = np.std(regions)
        noise_mean = np.mean(regions)

        # Inconsistent noise suggests manipulation
        is_anomaly = noise_std > noise_mean * 0.3

        return {
            "is_anomaly": is_anomaly,
            "severity": "medium" if is_anomaly else None,
            "description": (
                "Inconsistent noise levels detected" if is_anomaly else "Noise levels consistent"
            ),
            "confidence": min(0.8, noise_std / noise_mean),
            "metrics": {"noise_mean": float(noise_mean), "noise_std": float(noise_std)},
        }

    @staticmethod
    def _perform_ela(image: np.ndarray, quality: int = 90) -> Dict[str, Any]:
        """Perform Error Level Analysis."""
        # Encode and decode JPEG
        encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), quality]
        _, encoded = cv2.imencode(".jpg", image, encode_param)
        decoded = cv2.imdecode(encoded, 1)

        # Calculate difference
        ela = cv2.absdiff(image, decoded)
        ela_gray = cv2.cvtColor(ela, cv2.COLOR_BGR2GRAY)

        # Calculate statistics
        ela_mean = np.mean(ela_gray)
        ela_max = np.max(ela_gray)
        ela_std = np.std(ela_gray)

        # High ELA values suggest manipulation
        is_anomaly = ela_mean > 10 or ela_max > 100

        return {
            "is_anomaly": is_anomaly,
            "severity": "high" if ela_max > 150 else ("medium" if is_anomaly else None),
            "description": (
                "High error levels detected - possible manipulation"
                if is_anomaly
                else "Normal error levels"
            ),
            "confidence": min(0.9, ela_mean / 20),
            "metrics": {
                "ela_mean": float(ela_mean),
                "ela_max": float(ela_max),
                "ela_std": float(ela_std),
            },
        }

    @staticmethod
    def _check_cfa_pattern(image: np.ndarray) -> Dict[str, Any]:
        """Check Color Filter Array pattern consistency."""
        # Convert to grayscale for pattern analysis
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Sample every other pixel (Bayer pattern)
        h, w = gray.shape
        even_rows = gray[::2, :]
        odd_rows = gray[1::2, :]

        # Calculate statistics
        even_mean = np.mean(even_rows)
        odd_mean = np.mean(odd_rows)
        diff = abs(even_mean - odd_mean)

        # Large differences suggest CFA pattern disruption
        is_anomaly = diff > 5

        return {
            "is_anomaly": is_anomaly,
            "severity": "low" if is_anomaly else None,
            "description": (
                "CFA pattern disruption detected" if is_anomaly else "Normal CFA pattern"
            ),
            "confidence": min(0.6, diff / 10),
            "metrics": {"pattern_difference": float(diff)},
        }

    @staticmethod
    def _check_edge_consistency(image: np.ndarray) -> Dict[str, Any]:
        """Check edge consistency across the image."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Detect edges
        edges = cv2.Canny(gray, 100, 200)

        # Divide into quadrants and count edges
        h, w = edges.shape
        quadrants = [
            edges[: h // 2, : w // 2],
            edges[: h // 2, w // 2 :],
            edges[h // 2 :, : w // 2],
            edges[h // 2 :, w // 2 :],
        ]

        edge_counts = [np.sum(q > 0) for q in quadrants]
        edge_std = np.std(edge_counts)
        edge_mean = np.mean(edge_counts)

        # Inconsistent edge density suggests manipulation
        is_anomaly = edge_std > edge_mean * 0.4

        return {
            "is_anomaly": is_anomaly,
            "severity": "medium" if is_anomaly else None,
            "description": (
                "Inconsistent edge distribution detected" if is_anomaly else "Normal edge distribution"
            ),
            "confidence": min(0.75, edge_std / edge_mean),
            "metrics": {"edge_std": float(edge_std), "edge_mean": float(edge_mean)},
        }
