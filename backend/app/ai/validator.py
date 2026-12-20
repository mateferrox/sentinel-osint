from app.models.intelligence import (IntelligenceOutput)
from app.ai.context_builder import (IntelligenceContext)


class OutputValidationError(ValueError):
    pass


class IntelligenceOutputValidator:
    
    def validate(self, output: IntelligenceOutput, context: IntelligenceContext) -> None:
        allowed_ids = {
            evidence.evidence_id
            for evidence in context.evidences
        }

        if not output.executive_summary.strip():
            raise OutputValidationError("Empty executive summary")

        if len(output.executive_summary) > 4000:
            raise OutputValidationError("Executive summary too long")
        
        if len(output.findings) > 100:
            raise OutputValidationError("Too many findings")
        
        for finding in output.findings:
            if not finding.evidence_ids:
                raise OutputValidationError("Finding without evidence references")
            
            referenced_ids = set(finding.evidence_ids)
            unknown_ids = (referenced_ids - allowed_ids)

            if unknown_ids:
                raise OutputValidationError("Unknown evidence references")
            
            if not finding.title.strip():
                raise OutputValidationError("Empty finding title")
            
            if not finding.explanation.strip():
                raise OutputValidationError("Empty finding explanation")
            
            if len(finding.explanation) > 2000:
                raise OutputValidationError("Finding explanation too long")
        
        if not output.limitations:
            raise OutputValidationError("Missing report limitations")
        
        