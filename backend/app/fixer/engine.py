"""
Fix Engine

Main engine for automated fix generation and validation.
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict

from .generator import FixGenerator, CodeFix
from .validator import FixValidator, ValidationResult
from .patterns import FixPatternLibrary


@dataclass
class ValidatedFix:
    """Fix with validation results"""
    fix: CodeFix
    validation: ValidationResult
    is_recommended: bool
    overall_confidence: float


class FixEngine:
    """Main fix engine"""
    
    def __init__(self):
        self.generator = FixGenerator()
        self.validator = FixValidator()
        self.pattern_library = FixPatternLibrary()
    
    def generate_and_validate_fixes(
        self,
        code: str,
        vulnerability_type: str,
        language: str,
        line_number: int = None,
        max_fixes: int = 3
    ) -> List[ValidatedFix]:
        """
        Generate and validate fixes
        
        Args:
            code: Vulnerable code
            vulnerability_type: Type of vulnerability
            language: Programming language
            line_number: Line number of vulnerability
            max_fixes: Maximum number of fixes to return
        
        Returns:
            List of validated fixes
        """
        # Generate fixes
        fixes = self.generator.generate_fixes(
            code, vulnerability_type, language, line_number
        )
        
        if not fixes:
            return []
        
        # Validate each fix
        validated_fixes = []
        for fix in fixes:
            validation = self.validator.validate(fix.fixed_code, language)
            
            # Calculate overall confidence
            overall_confidence = self._calculate_overall_confidence(
                fix.confidence, validation.quality_score
            )
            
            # Determine if recommended
            is_recommended = (
                validation.is_valid and
                validation.quality_score >= 0.7 and
                overall_confidence >= 0.75
            )
            
            validated_fixes.append(ValidatedFix(
                fix=fix,
                validation=validation,
                is_recommended=is_recommended,
                overall_confidence=overall_confidence
            ))
        
        # Sort by overall confidence
        validated_fixes.sort(key=lambda x: x.overall_confidence, reverse=True)
        
        return validated_fixes[:max_fixes]
    
    def get_best_fix(
        self,
        code: str,
        vulnerability_type: str,
        language: str,
        line_number: int = None
    ) -> Optional[ValidatedFix]:
        """Get the best validated fix"""
        fixes = self.generate_and_validate_fixes(
            code, vulnerability_type, language, line_number, max_fixes=1
        )
        
        return fixes[0] if fixes else None
    
    def generate_fix_report(
        self,
        code: str,
        vulnerability_type: str,
        language: str,
        line_number: int = None
    ) -> Dict[str, Any]:
        """
        Generate comprehensive fix report
        
        Returns:
            Detailed fix report with all options
        """
        validated_fixes = self.generate_and_validate_fixes(
            code, vulnerability_type, language, line_number
        )
        
        if not validated_fixes:
            return {
                "success": False,
                "message": "No fixes available for this vulnerability",
                "vulnerability_type": vulnerability_type,
                "language": language,
                "fixes": []
            }
        
        # Get best fix
        best_fix = validated_fixes[0]
        
        # Format fixes for report
        fixes_data = []
        for vf in validated_fixes:
            fixes_data.append({
                "fix_id": vf.fix.fix_id,
                "description": vf.fix.description,
                "explanation": vf.fix.explanation,
                "confidence": vf.fix.confidence,
                "pattern_used": vf.fix.pattern_used,
                "original_code": vf.fix.original_code,
                "fixed_code": vf.fix.fixed_code,
                "diff": vf.fix.diff,
                "line_start": vf.fix.line_start,
                "line_end": vf.fix.line_end,
                "validation": {
                    "is_valid": vf.validation.is_valid,
                    "syntax_valid": vf.validation.syntax_valid,
                    "quality_score": vf.validation.quality_score,
                    "issues": vf.validation.issues,
                    "warnings": vf.validation.warnings,
                    "suggestions": vf.validation.suggestions
                },
                "is_recommended": vf.is_recommended,
                "overall_confidence": vf.overall_confidence
            })
        
        return {
            "success": True,
            "vulnerability_type": vulnerability_type,
            "language": language,
            "total_fixes": len(validated_fixes),
            "recommended_fix": fixes_data[0] if best_fix.is_recommended else None,
            "fixes": fixes_data,
            "summary": {
                "best_confidence": best_fix.overall_confidence,
                "all_valid": all(vf.validation.is_valid for vf in validated_fixes),
                "has_recommended": any(vf.is_recommended for vf in validated_fixes)
            }
        }
    
    def generate_github_suggestion(
        self,
        code: str,
        vulnerability_type: str,
        language: str,
        line_number: int,
        file_path: str
    ) -> Optional[str]:
        """
        Generate GitHub suggestion comment format
        
        Returns:
            Markdown formatted suggestion for GitHub PR comments
        """
        best_fix = self.get_best_fix(code, vulnerability_type, language, line_number)
        
        if not best_fix or not best_fix.is_recommended:
            return None
        
        fix = best_fix.fix
        validation = best_fix.validation
        
        # Format as GitHub suggestion
        suggestion = f"""### 🔧 Suggested Fix: {fix.description}

**Confidence:** {fix.confidence * 100:.1f}% | **Quality Score:** {validation.quality_score * 100:.1f}%

**Explanation:** {fix.explanation}

```suggestion
{fix.fixed_code}
```

<details>
<summary>📊 Fix Details</summary>

**Pattern Used:** `{fix.pattern_used}`

**Validation:**
- ✅ Syntax Valid: {validation.syntax_valid}
- ✅ Quality Score: {validation.quality_score:.2f}/1.0
"""
        
        if validation.warnings:
            suggestion += "\n**⚠️ Warnings:**\n"
            for warning in validation.warnings:
                suggestion += f"- {warning}\n"
        
        if validation.suggestions:
            suggestion += "\n**💡 Additional Suggestions:**\n"
            for sugg in validation.suggestions:
                suggestion += f"- {sugg}\n"
        
        suggestion += "\n</details>"
        
        return suggestion
    
    def _calculate_overall_confidence(
        self,
        fix_confidence: float,
        quality_score: float
    ) -> float:
        """Calculate overall confidence combining fix and validation"""
        # Weighted average: 60% fix confidence, 40% quality score
        return (fix_confidence * 0.6) + (quality_score * 0.4)
    
    def get_supported_types(self) -> List[str]:
        """Get supported vulnerability types"""
        return self.pattern_library.get_supported_types()
    
    def get_supported_languages(self, vulnerability_type: str = None) -> List[str]:
        """Get supported languages"""
        return self.pattern_library.get_supported_languages(vulnerability_type)
    
    def get_fix_statistics(self) -> Dict[str, Any]:
        """Get fix engine statistics"""
        all_patterns = self.pattern_library.get_all_patterns()
        
        total_patterns = sum(len(patterns) for patterns in all_patterns.values())
        
        patterns_by_language = {}
        for patterns in all_patterns.values():
            for pattern in patterns:
                lang = pattern.language
                patterns_by_language[lang] = patterns_by_language.get(lang, 0) + 1
        
        return {
            "total_vulnerability_types": len(all_patterns),
            "total_patterns": total_patterns,
            "supported_languages": self.get_supported_languages(),
            "patterns_by_language": patterns_by_language,
            "patterns_by_type": {
                vtype: len(patterns)
                for vtype, patterns in all_patterns.items()
            }
        }
