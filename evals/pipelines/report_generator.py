"""
Report generation and metrics aggregation for evaluation pipeline
"""

import json
import argparse
from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime
from collections import defaultdict

from evals.utils.helpers import safe_divide, format_duration
from evals.utils.confidence_intervals import (
    calculate_ci_for_metric,
    format_ci_for_display,
    ConfidenceInterval
)


def aggregate_metrics(report_files: List[Path]) -> Dict[str, Any]:
    """
    Aggregate metrics from multiple test report files
    
    Args:
        report_files: List of JSON report file paths
        
    Returns:
        Aggregated metrics dictionary with hierarchical CIs
    """
    aggregated = {
        "timestamp": datetime.now().isoformat(),
        "total_tests": 0,
        "total_passed": 0,
        "total_failed": 0,
        "total_skipped": 0,
        "total_duration": 0.0,
        "metrics": {
            "containment_rate": [],
            "fcr_rate": [],
            "answer_correctness": [],
            "tool_accuracy": [],
            "faithfulness": [],
            "latency_p95": []
        },
        "by_category": defaultdict(lambda: {
            "tests": 0,
            "passed": 0,
            "failed": 0,
            "duration": 0.0,
            "metrics": defaultdict(list)  # Track metrics per category
        }),
        "by_layer": defaultdict(lambda: {
            "tests": 0,
            "passed": 0,
            "failed": 0,
            "metrics": defaultdict(list)  # Track metrics per layer
        }),
        "by_failure_mode": defaultdict(lambda: {
            "tests": 0,
            "passed": 0,
            "failed": 0,
            "metrics": defaultdict(list)  # Track metrics per failure mode
        })
    }
    
    for report_file in report_files:
        if not report_file.exists():
            print(f"Warning: Report file not found: {report_file}")
            continue
        
        try:
            with open(report_file, 'r') as f:
                report = json.load(f)
            
            # Aggregate test counts
            summary = report.get("summary", {})
            aggregated["total_tests"] += summary.get("total", 0)
            aggregated["total_passed"] += summary.get("passed", 0)
            aggregated["total_failed"] += summary.get("failed", 0)
            aggregated["total_skipped"] += summary.get("skipped", 0)
            aggregated["total_duration"] += summary.get("duration", 0.0)
            
            # Aggregate metrics from tests
            for test in report.get("tests", []):
                # Extract category and layer from markers or path
                markers = test.get("markers", [])
                
                # Category aggregation
                category = None
                for marker in markers:
                    if marker in ["core_task", "multi_turn", "edge_case", "guardrail", "multilang"]:
                        category = marker
                        break
                
                # Failure mode extraction (from test name or metadata)
                failure_mode = test.get("metadata", {}).get("failure_mode")
                if not failure_mode:
                    # Try to extract from test name (e.g., "test_shipping_issue")
                    test_name = test.get("nodeid", "").lower()
                    if "shipping" in test_name:
                        failure_mode = "shipping"
                    elif "return" in test_name:
                        failure_mode = "returns"
                    elif "account" in test_name:
                        failure_mode = "account"
                    elif "product" in test_name:
                        failure_mode = "product"
                    elif "technical" in test_name or "tech" in test_name:
                        failure_mode = "technical"
                    elif "payment" in test_name:
                        failure_mode = "payment"
                
                # Extract metric values from test metadata
                metadata = test.get("metadata", {})
                test_metrics = {}
                for metric_name in aggregated["metrics"].keys():
                    if metric_name in metadata:
                        test_metrics[metric_name] = metadata[metric_name]
                
                if category:
                    cat_data = aggregated["by_category"][category]
                    cat_data["tests"] += 1
                    if test.get("outcome") == "passed":
                        cat_data["passed"] += 1
                    elif test.get("outcome") == "failed":
                        cat_data["failed"] += 1
                    cat_data["duration"] += test.get("duration", 0.0)
                    
                    # Store metrics per category
                    for metric_name, value in test_metrics.items():
                        cat_data["metrics"][metric_name].append(value)
                
                # Failure mode aggregation
                if failure_mode:
                    fm_data = aggregated["by_failure_mode"][failure_mode]
                    fm_data["tests"] += 1
                    if test.get("outcome") == "passed":
                        fm_data["passed"] += 1
                    elif test.get("outcome") == "failed":
                        fm_data["failed"] += 1
                    
                    # Store metrics per failure mode
                    for metric_name, value in test_metrics.items():
                        fm_data["metrics"][metric_name].append(value)
                
                # Layer aggregation
                for marker in markers:
                    if marker.startswith("layer"):
                        layer_data = aggregated["by_layer"][marker]
                        layer_data["tests"] += 1
                        if test.get("outcome") == "passed":
                            layer_data["passed"] += 1
                        elif test.get("outcome") == "failed":
                            layer_data["failed"] += 1
                        
                        # Store metrics per layer
                        for metric_name, value in test_metrics.items():
                            layer_data["metrics"][metric_name].append(value)
                
                # Overall metrics aggregation
                for metric_name, value in test_metrics.items():
                    aggregated["metrics"][metric_name].append(value)
            
        except Exception as e:
            print(f"Error processing {report_file}: {e}")
            continue
    
    # Calculate average metrics with confidence intervals
    final_metrics = {}
    for metric_name, values in aggregated["metrics"].items():
        if values:
            mean_val = sum(values) / len(values)
            
            # Calculate confidence interval
            try:
                ci = calculate_ci_for_metric(
                    metric_name=metric_name,
                    values=values,
                    confidence=0.95
                )
                
                final_metrics[metric_name] = {
                    "mean": mean_val,
                    "min": min(values),
                    "max": max(values),
                    "count": len(values),
                    "std": _calculate_std(values),
                    "confidence_interval": ci.to_dict()
                }
            except Exception as e:
                # Fallback without CI if calculation fails
                print(f"Warning: Could not calculate CI for {metric_name}: {e}")
                final_metrics[metric_name] = {
                    "mean": mean_val,
                    "min": min(values),
                    "max": max(values),
                    "count": len(values),
                    "std": _calculate_std(values)
                }
        else:
            final_metrics[metric_name] = {
                "mean": 0.0,
                "min": 0.0,
                "max": 0.0,
                "count": 0,
                "std": 0.0
            }
    
    aggregated["metrics"] = final_metrics
    
    # Calculate CIs for metrics by category
    for category, cat_data in aggregated["by_category"].items():
        cat_metrics = {}
        for metric_name, values in cat_data["metrics"].items():
            if values:
                try:
                    ci = calculate_ci_for_metric(
                        metric_name=metric_name,
                        values=values,
                        confidence=0.95
                    )
                    cat_metrics[metric_name] = {
                        "mean": sum(values) / len(values),
                        "count": len(values),
                        "confidence_interval": ci.to_dict()
                    }
                except Exception as e:
                    cat_metrics[metric_name] = {
                        "mean": sum(values) / len(values),
                        "count": len(values)
                    }
        cat_data["metrics"] = cat_metrics
    
    # Calculate CIs for metrics by failure mode
    for failure_mode, fm_data in aggregated["by_failure_mode"].items():
        fm_metrics = {}
        for metric_name, values in fm_data["metrics"].items():
            if values:
                try:
                    ci = calculate_ci_for_metric(
                        metric_name=metric_name,
                        values=values,
                        confidence=0.95
                    )
                    fm_metrics[metric_name] = {
                        "mean": sum(values) / len(values),
                        "count": len(values),
                        "confidence_interval": ci.to_dict()
                    }
                except Exception as e:
                    fm_metrics[metric_name] = {
                        "mean": sum(values) / len(values),
                        "count": len(values)
                    }
        fm_data["metrics"] = fm_metrics
    
    # Calculate CIs for metrics by layer
    for layer, layer_data in aggregated["by_layer"].items():
        layer_metrics = {}
        for metric_name, values in layer_data["metrics"].items():
            if values:
                try:
                    ci = calculate_ci_for_metric(
                        metric_name=metric_name,
                        values=values,
                        confidence=0.95
                    )
                    layer_metrics[metric_name] = {
                        "mean": sum(values) / len(values),
                        "count": len(values),
                        "confidence_interval": ci.to_dict()
                    }
                except Exception as e:
                    layer_metrics[metric_name] = {
                        "mean": sum(values) / len(values),
                        "count": len(values)
                    }
        layer_data["metrics"] = layer_metrics
    
    # Convert defaultdicts to regular dicts
    aggregated["by_category"] = dict(aggregated["by_category"])
    aggregated["by_layer"] = dict(aggregated["by_layer"])
    
    # Calculate pass rates
    aggregated["overall_pass_rate"] = safe_divide(
        aggregated["total_passed"],
        aggregated["total_tests"]
    )
    
    return aggregated


def _calculate_std(values: List[float]) -> float:
    """Calculate standard deviation"""
    if len(values) < 2:
        return 0.0
    mean = sum(values) / len(values)
    variance = sum((x - mean) ** 2 for x in values) / (len(values) - 1)
    return variance ** 0.5


def generate_html_report(aggregated_metrics: Dict[str, Any], output_path: Path):
    """
    Generate HTML report from aggregated metrics
    
    Args:
        aggregated_metrics: Aggregated metrics dictionary
        output_path: Path to write HTML report
    """
    html_template = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>WooCommerce Agent Evaluation Report</title>
        <style>
            body {{
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                margin: 0;
                padding: 20px;
                background-color: #f5f5f5;
            }}
            .container {{
                max-width: 1200px;
                margin: 0 auto;
                background: white;
                padding: 30px;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }}
            h1 {{
                color: #333;
                border-bottom: 3px solid #007bff;
                padding-bottom: 10px;
            }}
            h2 {{
                color: #555;
                margin-top: 30px;
            }}
            .summary {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 20px;
                margin: 20px 0;
            }}
            .metric-card {{
                background: #f8f9fa;
                padding: 20px;
                border-radius: 6px;
                border-left: 4px solid #007bff;
            }}
            .metric-card.success {{
                border-left-color: #28a745;
            }}
            .metric-card.warning {{
                border-left-color: #ffc107;
            }}
            .metric-card.danger {{
                border-left-color: #dc3545;
            }}
            .metric-card h3 {{
                margin: 0 0 10px 0;
                font-size: 14px;
                color: #666;
                text-transform: uppercase;
            }}
            .metric-card .value {{
                font-size: 32px;
                font-weight: bold;
                color: #333;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin: 20px 0;
            }}
            th, td {{
                padding: 12px;
                text-align: left;
                border-bottom: 1px solid #ddd;
            }}
            th {{
                background-color: #f8f9fa;
                font-weight: 600;
                color: #555;
            }}
            tr:hover {{
                background-color: #f8f9fa;
            }}
            .badge {{
                display: inline-block;
                padding: 4px 8px;
                border-radius: 4px;
                font-size: 12px;
                font-weight: 600;
            }}
            .badge.success {{
                background-color: #d4edda;
                color: #155724;
            }}
            .badge.danger {{
                background-color: #f8d7da;
                color: #721c24;
            }}
            .timestamp {{
                color: #666;
                font-size: 14px;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🤖 WooCommerce AI Agent Evaluation Report</h1>
            <p class="timestamp">Generated: {timestamp}</p>
            
            <h2>📊 Test Summary</h2>
            <div class="summary">
                <div class="metric-card">
                    <h3>Total Tests</h3>
                    <div class="value">{total_tests}</div>
                </div>
                <div class="metric-card success">
                    <h3>Passed</h3>
                    <div class="value">{total_passed}</div>
                </div>
                <div class="metric-card danger">
                    <h3>Failed</h3>
                    <div class="value">{total_failed}</div>
                </div>
                <div class="metric-card">
                    <h3>Pass Rate</h3>
                    <div class="value">{pass_rate:.1%}</div>
                </div>
                <div class="metric-card">
                    <h3>Duration</h3>
                    <div class="value">{duration}</div>
                </div>
            </div>
            
            <h2>🎯 Key Metrics</h2>
            <table>
                <thead>
                    <tr>
                        <th>Metric</th>
                        <th>Mean</th>
                        <th>95% CI</th>
                        <th>Min</th>
                        <th>Max</th>
                        <th>Target</th>
                        <th>Status</th>
                    </tr>
                </thead>
                <tbody>
                    {metrics_rows}
                </tbody>
            </table>
            
            <h2>📂 Results by Category</h2>
            <table>
                <thead>
                    <tr>
                        <th>Category</th>
                        <th>Tests</th>
                        <th>Passed</th>
                        <th>Failed</th>
                        <th>Pass Rate</th>
                    </tr>
                </thead>
                <tbody>
                    {category_rows}
                </tbody>
            </table>
            
            <h2>🏗️ Results by Layer</h2>
            <table>
                <thead>
                    <tr>
                        <th>Layer</th>
                        <th>Tests</th>
                        <th>Passed</th>
                        <th>Failed</th>
                        <th>Pass Rate</th>
                    </tr>
                </thead>
                <tbody>
                    {layer_rows}
                </tbody>
            </table>
        </div>
    </body>
    </html>
    """
    
    # Prepare metrics rows
    metric_targets = {
        "containment_rate": 0.85,
        "fcr_rate": 0.70,
        "answer_correctness": 0.90,
        "tool_accuracy": 0.92,
        "faithfulness": 0.95,
        "latency_p95": 3.0
    }
    
    metrics_rows = ""
    for metric_name, metric_data in aggregated_metrics["metrics"].items():
        mean_val = metric_data["mean"]
        target = metric_targets.get(metric_name, 0.0)
        
        # Get confidence interval if available
        ci_data = metric_data.get("confidence_interval")
        if ci_data:
            ci_str = f"[{ci_data['lower_bound']:.3f}, {ci_data['upper_bound']:.3f}]"
            ci_interpretation = ci_data.get('interpretation', '')
            ci_title = f"title='{ci_interpretation}'"
        else:
            ci_str = "N/A"
            ci_title = ""
        
        if metric_name == "latency_p95":
            status = "success" if mean_val <= target else "danger"
        else:
            status = "success" if mean_val >= target else "danger"
        
        badge_class = "success" if status == "success" else "danger"
        badge_text = "✓ Pass" if status == "success" else "✗ Fail"
        
        metrics_rows += f"""
        <tr>
            <td>{metric_name.replace('_', ' ').title()}</td>
            <td>{mean_val:.3f}</td>
            <td {ci_title}>{ci_str}</td>
            <td>{metric_data['min']:.3f}</td>
            <td>{metric_data['max']:.3f}</td>
            <td>{target:.3f}</td>
            <td><span class="badge {badge_class}">{badge_text}</span></td>
        </tr>
        """
    
    # Prepare category rows
    category_rows = ""
    for category, cat_data in aggregated_metrics["by_category"].items():
        pass_rate = safe_divide(cat_data["passed"], cat_data["tests"])
        badge_class = "success" if pass_rate >= 0.8 else "danger"
        
        category_rows += f"""
        <tr>
            <td>{category.replace('_', ' ').title()}</td>
            <td>{cat_data['tests']}</td>
            <td>{cat_data['passed']}</td>
            <td>{cat_data['failed']}</td>
            <td><span class="badge {badge_class}">{pass_rate:.1%}</span></td>
        </tr>
        """
    
    # Prepare layer rows
    layer_rows = ""
    for layer, layer_data in aggregated_metrics["by_layer"].items():
        pass_rate = safe_divide(layer_data["passed"], layer_data["tests"])
        badge_class = "success" if pass_rate >= 0.8 else "danger"
        
        layer_rows += f"""
        <tr>
            <td>{layer.replace('_', ' ').title()}</td>
            <td>{layer_data['tests']}</td>
            <td>{layer_data['passed']}</td>
            <td>{layer_data['failed']}</td>
            <td><span class="badge {badge_class}">{pass_rate:.1%}</span></td>
        </tr>
        """
    
    # Fill template
    html_content = html_template.format(
        timestamp=aggregated_metrics["timestamp"],
        total_tests=aggregated_metrics["total_tests"],
        total_passed=aggregated_metrics["total_passed"],
        total_failed=aggregated_metrics["total_failed"],
        pass_rate=aggregated_metrics["overall_pass_rate"],
        duration=format_duration(aggregated_metrics["total_duration"]),
        metrics_rows=metrics_rows,
        category_rows=category_rows if category_rows else "<tr><td colspan='5'>No category data</td></tr>",
        layer_rows=layer_rows if layer_rows else "<tr><td colspan='5'>No layer data</td></tr>"
    )
    
    # Write to file
    with open(output_path, 'w') as f:
        f.write(html_content)
    
    print(f"HTML report generated: {output_path}")


def generate_report(input_dir: Path, output_json: Path, output_html: Path = None):
    """
    Generate comprehensive report from test results
    
    Args:
        input_dir: Directory containing test report JSON files
        output_json: Path to write aggregated JSON
        output_html: Optional path to write HTML report
    """
    # Find all JSON report files
    report_files = list(input_dir.rglob("*_report.json"))
    
    if not report_files:
        print(f"No report files found in {input_dir}")
        return
    
    print(f"Found {len(report_files)} report files")
    
    # Aggregate metrics
    aggregated = aggregate_metrics(report_files)
    
    # Write JSON
    output_json.parent.mkdir(parents=True, exist_ok=True)
    with open(output_json, 'w') as f:
        json.dump(aggregated, f, indent=2)
    
    print(f"Aggregated metrics written to: {output_json}")
    
    # Generate HTML if requested
    if output_html:
        generate_html_report(aggregated, output_html)


def main():
    """CLI entry point"""
    parser = argparse.ArgumentParser(description="Generate evaluation report")
    parser.add_argument("--input-dir", type=Path, required=True, help="Input directory with report files")
    parser.add_argument("--output", type=Path, default=Path("reports/aggregated_metrics.json"), help="Output JSON path")
    parser.add_argument("--output-html", type=Path, help="Output HTML path")
    
    args = parser.parse_args()
    
    generate_report(args.input_dir, args.output, args.output_html)


if __name__ == "__main__":
    main()
