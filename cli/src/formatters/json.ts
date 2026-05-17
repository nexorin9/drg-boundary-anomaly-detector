export interface AnalysisResult {
  summary?: {
    total_records?: number;
    boundary_cases?: number;
    misclassification_rate?: number;
  };
  department_risks?: DepartmentRisk[];
  doctor_risks?: DoctorRisk[];
  correction_suggestions?: CorrectionSuggestion[];
  boundary_cases?: BoundaryCase[];
}

export interface DepartmentRisk {
  name: string;
  risk_score: number;
  misclassification_rate: number;
  cases: number;
}

export interface DoctorRisk {
  name: string;
  department: string;
  risk_score: number;
  misclassification_rate: number;
  cases: number;
}

export interface CorrectionSuggestion {
  type: string;
  description: string;
  action: string;
  expected_effect: string;
}

export interface BoundaryCase {
  patient_id: string;
  error_type: string;
  expected_drg: string;
  actual_drg: string;
  risk_score: number;
}

export class JsonFormatter {
  formatAnalysisResult(data: AnalysisResult): string {
    return JSON.stringify(data, null, 2);
  }

  formatDepartmentRisk(dept: DepartmentRisk): string {
    return JSON.stringify({
      department: dept.name,
      risk_score: dept.risk_score,
      misclassification_rate: dept.misclassification_rate,
      total_cases: dept.cases
    }, null, 2);
  }

  formatDoctorRisk(doc: DoctorRisk): string {
    return JSON.stringify({
      doctor: doc.name,
      department: doc.department,
      risk_score: doc.risk_score,
      misclassification_rate: doc.misclassification_rate,
      total_cases: doc.cases
    }, null, 2);
  }

  formatCorrectionSuggestion(suggestion: CorrectionSuggestion): string {
    return JSON.stringify(suggestion, null, 2);
  }

  formatSummary(data: AnalysisResult['summary']): string {
    return JSON.stringify(data, null, 2);
  }
}

export const jsonFormatter = new JsonFormatter();