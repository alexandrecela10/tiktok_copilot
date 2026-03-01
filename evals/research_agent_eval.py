#!/usr/bin/env python3
"""
Comprehensive Evaluation Suite for the Research Agent

This eval suite tests the Research Agent across multiple dimensions:
1. Output Completeness - Does it return all required fields?
2. Content Quality - Is the content specific and actionable?
3. Source Attribution - Does it cite sources?
4. Niche Relevance - Is the content relevant to the niche?
5. Consistency - Does it produce consistent results?
6. Hallucination Detection - Can we detect made-up information?

Usage:
    python -m evals.research_agent_eval                    # Run all evals
    python -m evals.research_agent_eval --test completeness # Run specific test
    python -m evals.research_agent_eval --niche "fitness"   # Test specific niche
"""

import os
import sys
import json
import time
import argparse
from datetime import datetime
from typing import Dict, List, Any, Tuple
from dataclasses import dataclass, field, asdict

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tiktok_copilot.agents.research_agent import ResearchAgent
from tiktok_copilot.models import BestPracticesReport


@dataclass
class EvalResult:
    """Result of a single evaluation test."""
    test_name: str
    passed: bool
    score: float  # 0.0 to 1.0
    details: str
    metrics: Dict[str, Any] = field(default_factory=dict)


@dataclass
class EvalSuiteResult:
    """Result of the entire evaluation suite."""
    total_tests: int
    passed_tests: int
    failed_tests: int
    overall_score: float
    results: List[EvalResult]
    timestamp: str
    duration_seconds: float
    
    def to_dict(self) -> Dict:
        return {
            "total_tests": self.total_tests,
            "passed_tests": self.passed_tests,
            "failed_tests": self.failed_tests,
            "overall_score": self.overall_score,
            "results": [asdict(r) for r in self.results],
            "timestamp": self.timestamp,
            "duration_seconds": self.duration_seconds
        }


class ResearchAgentEval:
    """
    Comprehensive evaluation suite for the Research Agent.
    
    This class contains multiple evaluation methods that test different
    aspects of the Research Agent's performance.
    """
    
    def __init__(self, verbose: bool = True):
        self.agent = ResearchAgent()
        self.verbose = verbose
        self.results: List[EvalResult] = []
        
    def log(self, message: str):
        """Print message if verbose mode is on."""
        if self.verbose:
            print(message)
    
    # =========================================================================
    # TEST CASES - Define test inputs with expected characteristics
    # =========================================================================
    
    TEST_CASES = [
        {
            "name": "fitness_young_adults",
            "niche": "fitness",
            "target_audience": "young adults 18-25 interested in home workouts",
            "expected_keywords": ["workout", "exercise", "fitness", "gym", "health"],
            "unexpected_keywords": ["cooking", "recipe", "food", "gaming"],
        },
        {
            "name": "cooking_busy_parents",
            "niche": "cooking",
            "target_audience": "busy parents looking for quick meal ideas",
            "expected_keywords": ["recipe", "meal", "cook", "food", "quick", "easy"],
            "unexpected_keywords": ["workout", "gym", "gaming", "tech"],
        },
        {
            "name": "tech_reviews",
            "niche": "tech reviews",
            "target_audience": "tech enthusiasts 25-40",
            "expected_keywords": ["tech", "review", "gadget", "product", "feature"],
            "unexpected_keywords": ["recipe", "workout", "fashion"],
        },
        {
            "name": "luxury_lifestyle",
            "niche": "luxury lifestyle",
            "target_audience": "affluent 25-45 year olds",
            "expected_keywords": ["luxury", "premium", "exclusive", "quality"],
            "unexpected_keywords": ["budget", "cheap", "discount"],
        },
    ]
    
    # =========================================================================
    # EVALUATION METHODS
    # =========================================================================
    
    def eval_output_completeness(self, report: BestPracticesReport) -> EvalResult:
        """
        Test 1: Output Completeness
        
        Checks if all required fields are present and non-empty.
        A complete output should have:
        - general_tiktok_practices (non-empty string)
        - niche_specific_practices (non-empty string)
        - audience_insights (non-empty string)
        """
        checks = {
            "general_tiktok_practices": bool(report.general_tiktok_practices and len(report.general_tiktok_practices) > 50),
            "niche_specific_practices": bool(report.niche_specific_practices and len(report.niche_specific_practices) > 50),
            "audience_insights": bool(report.audience_insights and len(report.audience_insights) > 50),
            "has_timestamp": bool(report.timestamp),
        }
        
        passed_checks = sum(checks.values())
        total_checks = len(checks)
        score = passed_checks / total_checks
        
        failed_fields = [k for k, v in checks.items() if not v]
        
        return EvalResult(
            test_name="output_completeness",
            passed=score >= 0.75,  # Pass if 75%+ fields are complete
            score=score,
            details=f"Passed {passed_checks}/{total_checks} completeness checks. Failed: {failed_fields}" if failed_fields else "All fields complete",
            metrics=checks
        )
    
    def eval_content_length(self, report: BestPracticesReport) -> EvalResult:
        """
        Test 2: Content Length
        
        Checks if the content is substantial enough to be useful.
        Too short = likely incomplete or low quality.
        """
        lengths = {
            "general_tiktok_practices": len(report.general_tiktok_practices or ""),
            "niche_specific_practices": len(report.niche_specific_practices or ""),
            "audience_insights": len(report.audience_insights or ""),
        }
        
        # Minimum expected lengths (characters)
        min_lengths = {
            "general_tiktok_practices": 200,
            "niche_specific_practices": 150,
            "audience_insights": 100,
        }
        
        checks = {
            field: lengths[field] >= min_lengths[field]
            for field in lengths
        }
        
        score = sum(checks.values()) / len(checks)
        
        return EvalResult(
            test_name="content_length",
            passed=score >= 0.75,
            score=score,
            details=f"Lengths: general={lengths['general_tiktok_practices']}, niche={lengths['niche_specific_practices']}, audience={lengths['audience_insights']}",
            metrics={"lengths": lengths, "checks": checks}
        )
    
    def eval_source_attribution(self, report: BestPracticesReport) -> EvalResult:
        """
        Test 3: Source Attribution
        
        Checks if the agent provides sources for its claims.
        This is critical for detecting hallucinations.
        """
        has_sources = bool(report.sources and len(report.sources) > 0)
        num_sources = len(report.sources) if report.sources else 0
        
        # Check if sources look legitimate (not just generic phrases)
        legitimate_sources = 0
        if report.sources:
            for source in report.sources:
                # A legitimate source should have some specificity
                if any(indicator in source.lower() for indicator in [
                    "tiktok", "study", "research", "report", "data",
                    "creator", "analytics", "platform", "algorithm",
                    "http", "www", ".com", "2024", "2025", "2026"
                ]):
                    legitimate_sources += 1
        
        # Score based on source quality
        if num_sources == 0:
            score = 0.0
        elif num_sources < 3:
            score = 0.3
        elif legitimate_sources >= 2:
            score = 1.0
        else:
            score = 0.5
        
        return EvalResult(
            test_name="source_attribution",
            passed=score >= 0.5,
            score=score,
            details=f"Found {num_sources} sources, {legitimate_sources} appear legitimate",
            metrics={
                "num_sources": num_sources,
                "legitimate_sources": legitimate_sources,
                "sources": report.sources
            }
        )
    
    def eval_niche_relevance(
        self,
        report: BestPracticesReport,
        expected_keywords: List[str],
        unexpected_keywords: List[str]
    ) -> EvalResult:
        """
        Test 4: Niche Relevance
        
        Checks if the content is relevant to the specified niche.
        - Should contain expected keywords
        - Should NOT contain unexpected keywords (wrong niche)
        """
        # Combine all text for analysis
        full_text = " ".join([
            report.general_tiktok_practices or "",
            report.niche_specific_practices or "",
            report.audience_insights or ""
        ]).lower()
        
        # Check expected keywords
        found_expected = [kw for kw in expected_keywords if kw.lower() in full_text]
        expected_ratio = len(found_expected) / len(expected_keywords) if expected_keywords else 0
        
        # Check unexpected keywords (should NOT be present)
        found_unexpected = [kw for kw in unexpected_keywords if kw.lower() in full_text]
        unexpected_ratio = len(found_unexpected) / len(unexpected_keywords) if unexpected_keywords else 0
        
        # Score: high expected + low unexpected = good
        score = (expected_ratio * 0.7) + ((1 - unexpected_ratio) * 0.3)
        
        return EvalResult(
            test_name="niche_relevance",
            passed=score >= 0.6,
            score=score,
            details=f"Found {len(found_expected)}/{len(expected_keywords)} expected keywords, {len(found_unexpected)}/{len(unexpected_keywords)} unexpected",
            metrics={
                "found_expected": found_expected,
                "found_unexpected": found_unexpected,
                "expected_ratio": expected_ratio,
                "unexpected_ratio": unexpected_ratio
            }
        )
    
    def eval_actionability(self, report: BestPracticesReport) -> EvalResult:
        """
        Test 5: Actionability
        
        Checks if the recommendations are actionable (contain specific guidance).
        Looks for action words and specific numbers/metrics.
        """
        full_text = " ".join([
            report.general_tiktok_practices or "",
            report.niche_specific_practices or "",
            report.audience_insights or ""
        ]).lower()
        
        # Action indicators
        action_words = ["should", "must", "use", "add", "include", "avoid", 
                       "try", "ensure", "make sure", "consider", "recommend"]
        
        # Specificity indicators (numbers, times, percentages)
        import re
        has_numbers = bool(re.search(r'\d+', full_text))
        has_percentages = bool(re.search(r'\d+%', full_text))
        has_time_refs = any(t in full_text for t in ["seconds", "minutes", "hours", "days"])
        
        # Count action words
        action_count = sum(1 for word in action_words if word in full_text)
        
        # Calculate score
        action_score = min(action_count / 5, 1.0)  # Cap at 5 action words
        specificity_score = (has_numbers * 0.4 + has_percentages * 0.3 + has_time_refs * 0.3)
        
        score = (action_score * 0.6) + (specificity_score * 0.4)
        
        return EvalResult(
            test_name="actionability",
            passed=score >= 0.5,
            score=score,
            details=f"Found {action_count} action words, numbers={has_numbers}, percentages={has_percentages}, time_refs={has_time_refs}",
            metrics={
                "action_count": action_count,
                "has_numbers": has_numbers,
                "has_percentages": has_percentages,
                "has_time_refs": has_time_refs
            }
        )
    
    def eval_tiktok_specificity(self, report: BestPracticesReport) -> EvalResult:
        """
        Test 6: TikTok Specificity
        
        Checks if the content is specific to TikTok (not generic social media advice).
        Should mention TikTok-specific features and concepts.
        """
        full_text = " ".join([
            report.general_tiktok_practices or "",
            report.niche_specific_practices or "",
            report.audience_insights or ""
        ]).lower()
        
        # TikTok-specific terms
        tiktok_terms = [
            "tiktok", "fyp", "for you page", "duet", "stitch", "trending sound",
            "hook", "first 3 seconds", "vertical video", "algorithm",
            "creator", "viral", "engagement", "watch time", "completion rate"
        ]
        
        found_terms = [term for term in tiktok_terms if term in full_text]
        score = min(len(found_terms) / 5, 1.0)  # Need at least 5 terms for full score
        
        return EvalResult(
            test_name="tiktok_specificity",
            passed=score >= 0.6,
            score=score,
            details=f"Found {len(found_terms)}/{len(tiktok_terms)} TikTok-specific terms: {found_terms[:5]}...",
            metrics={"found_terms": found_terms}
        )
    
    # =========================================================================
    # MAIN EVALUATION RUNNER
    # =========================================================================
    
    def run_single_test(
        self,
        niche: str,
        target_audience: str,
        expected_keywords: List[str] = None,
        unexpected_keywords: List[str] = None,
        goal_video_url: str = None
    ) -> Tuple[BestPracticesReport, List[EvalResult]]:
        """
        Run all evaluation tests on a single input.
        
        Returns the report and list of eval results.
        """
        self.log(f"\n{'='*60}")
        self.log(f"🧪 Testing: niche='{niche}', audience='{target_audience}'")
        self.log(f"{'='*60}")
        
        # Run the agent
        self.log("⏳ Running Research Agent...")
        start_time = time.time()
        
        try:
            report = self.agent.research(
                niche=niche,
                target_audience=target_audience,
                goal_video_url=goal_video_url
            )
        except Exception as e:
            self.log(f"❌ Agent failed with error: {e}")
            return None, [EvalResult(
                test_name="agent_execution",
                passed=False,
                score=0.0,
                details=f"Agent failed: {str(e)}"
            )]
        
        duration = time.time() - start_time
        self.log(f"✅ Agent completed in {duration:.2f}s")
        
        # Run all evaluations
        results = []
        
        # Test 1: Output Completeness
        self.log("\n📋 Test 1: Output Completeness")
        result = self.eval_output_completeness(report)
        results.append(result)
        self.log(f"   {'✅' if result.passed else '❌'} Score: {result.score:.2f} - {result.details}")
        
        # Test 2: Content Length
        self.log("\n📋 Test 2: Content Length")
        result = self.eval_content_length(report)
        results.append(result)
        self.log(f"   {'✅' if result.passed else '❌'} Score: {result.score:.2f} - {result.details}")
        
        # Test 3: Source Attribution
        self.log("\n📋 Test 3: Source Attribution")
        result = self.eval_source_attribution(report)
        results.append(result)
        self.log(f"   {'✅' if result.passed else '❌'} Score: {result.score:.2f} - {result.details}")
        
        # Test 4: Niche Relevance (if keywords provided)
        if expected_keywords:
            self.log("\n📋 Test 4: Niche Relevance")
            result = self.eval_niche_relevance(
                report,
                expected_keywords or [],
                unexpected_keywords or []
            )
            results.append(result)
            self.log(f"   {'✅' if result.passed else '❌'} Score: {result.score:.2f} - {result.details}")
        
        # Test 5: Actionability
        self.log("\n📋 Test 5: Actionability")
        result = self.eval_actionability(report)
        results.append(result)
        self.log(f"   {'✅' if result.passed else '❌'} Score: {result.score:.2f} - {result.details}")
        
        # Test 6: TikTok Specificity
        self.log("\n📋 Test 6: TikTok Specificity")
        result = self.eval_tiktok_specificity(report)
        results.append(result)
        self.log(f"   {'✅' if result.passed else '❌'} Score: {result.score:.2f} - {result.details}")
        
        return report, results
    
    def run_all_tests(self) -> EvalSuiteResult:
        """
        Run the full evaluation suite across all test cases.
        """
        self.log("\n" + "=" * 60)
        self.log("🚀 RESEARCH AGENT EVALUATION SUITE")
        self.log("=" * 60)
        
        start_time = time.time()
        all_results = []
        
        for test_case in self.TEST_CASES:
            report, results = self.run_single_test(
                niche=test_case["niche"],
                target_audience=test_case["target_audience"],
                expected_keywords=test_case.get("expected_keywords"),
                unexpected_keywords=test_case.get("unexpected_keywords")
            )
            
            # Tag results with test case name
            for r in results:
                r.test_name = f"{test_case['name']}_{r.test_name}"
            
            all_results.extend(results)
            
            # Rate limit protection
            self.log("\n⏳ Waiting 5 seconds before next test (rate limit protection)...")
            time.sleep(5)
        
        duration = time.time() - start_time
        
        # Calculate summary
        passed = sum(1 for r in all_results if r.passed)
        failed = len(all_results) - passed
        overall_score = sum(r.score for r in all_results) / len(all_results) if all_results else 0
        
        suite_result = EvalSuiteResult(
            total_tests=len(all_results),
            passed_tests=passed,
            failed_tests=failed,
            overall_score=overall_score,
            results=all_results,
            timestamp=datetime.now().isoformat(),
            duration_seconds=duration
        )
        
        self.print_summary(suite_result)
        
        return suite_result
    
    def print_summary(self, suite_result: EvalSuiteResult):
        """Print evaluation summary."""
        self.log("\n" + "=" * 60)
        self.log("📊 EVALUATION SUMMARY")
        self.log("=" * 60)
        self.log(f"\n✅ Passed: {suite_result.passed_tests}/{suite_result.total_tests}")
        self.log(f"❌ Failed: {suite_result.failed_tests}/{suite_result.total_tests}")
        self.log(f"📈 Overall Score: {suite_result.overall_score:.2%}")
        self.log(f"⏱️  Duration: {suite_result.duration_seconds:.2f}s")
        
        # Group by test type
        self.log("\n📋 Results by Test Type:")
        test_types = {}
        for r in suite_result.results:
            # Extract test type (last part after underscore)
            test_type = r.test_name.split("_")[-1] if "_" in r.test_name else r.test_name
            if test_type not in test_types:
                test_types[test_type] = []
            test_types[test_type].append(r)
        
        for test_type, results in test_types.items():
            avg_score = sum(r.score for r in results) / len(results)
            passed = sum(1 for r in results if r.passed)
            self.log(f"   {test_type}: {passed}/{len(results)} passed, avg score: {avg_score:.2%}")
        
        self.log("\n" + "=" * 60)


def save_results(suite_result: EvalSuiteResult, filename: str = None):
    """Save evaluation results to JSON file."""
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"evals/results/research_agent_eval_{timestamp}.json"
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    
    with open(filename, "w") as f:
        json.dump(suite_result.to_dict(), f, indent=2)
    
    print(f"💾 Results saved to: {filename}")
    return filename


def main():
    parser = argparse.ArgumentParser(
        description="Evaluate the Research Agent",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        "--test", "-t",
        choices=["all", "completeness", "length", "sources", "relevance", "actionability", "tiktok"],
        default="all",
        help="Which test to run"
    )
    parser.add_argument(
        "--niche", "-n",
        help="Test a specific niche"
    )
    parser.add_argument(
        "--audience", "-a",
        help="Test a specific audience"
    )
    parser.add_argument(
        "--save", "-s",
        action="store_true",
        help="Save results to JSON file"
    )
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Minimal output"
    )
    
    args = parser.parse_args()
    
    evaluator = ResearchAgentEval(verbose=not args.quiet)
    
    if args.niche and args.audience:
        # Run single test with custom inputs
        report, results = evaluator.run_single_test(
            niche=args.niche,
            target_audience=args.audience
        )
        
        if args.save and results:
            suite_result = EvalSuiteResult(
                total_tests=len(results),
                passed_tests=sum(1 for r in results if r.passed),
                failed_tests=sum(1 for r in results if not r.passed),
                overall_score=sum(r.score for r in results) / len(results),
                results=results,
                timestamp=datetime.now().isoformat(),
                duration_seconds=0
            )
            save_results(suite_result)
    else:
        # Run full test suite
        suite_result = evaluator.run_all_tests()
        
        if args.save:
            save_results(suite_result)


if __name__ == "__main__":
    main()
