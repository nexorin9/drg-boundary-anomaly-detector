import * as fs from 'fs';
import * as path from 'path';

interface ReportOptions {
  verbose: boolean;
  output: string;
  args: string[];
}

export async function reportCommand(options: ReportOptions): Promise<void> {
  // Handle --input argument for analysis results
  const inputArg = options.args.find(arg => arg.startsWith('--input='));
  const inputPath = inputArg ? inputArg.replace('--input=', '') : (options.args.find(arg => !arg.startsWith('-')) || null);

  // Determine results path
  let resultsPath: string;
  if (inputPath) {
    resultsPath = inputPath;
  } else {
    const outputDir = options.output || './output';
    resultsPath = path.join(outputDir, 'analysis_results.json');
  }

  if (options.verbose) {
    console.log('[DEBUG] Generating reports...');
    console.log(`[DEBUG] Results path: ${resultsPath}`);
  }

  // Ensure output directory exists
  const outputDir = options.output || './output';
  if (!fs.existsSync(outputDir)) {
    fs.mkdirSync(outputDir, { recursive: true });
  }

  // Load analysis results
  if (!fs.existsSync(resultsPath)) {
    console.log(`No analysis results found at ${resultsPath}. Run "analyze" command first.`);
    return;
  }

  const results = JSON.parse(fs.readFileSync(resultsPath, 'utf-8'));

  // Generate reports
  await generateDepartmentReport(results, outputDir);
  await generateDoctorReport(results, outputDir);
  await generateCorrectionReport(results, outputDir);

  console.log('\n========== Reports Generated ==========\n');
  console.log(`Department report: ${path.join(outputDir, 'department_report.json')}`);
  console.log(`Doctor report: ${path.join(outputDir, 'doctor_report.json')}`);
  console.log(`Correction report: ${path.join(outputDir, 'correction_report.json')}`);
}

export async function generateDepartmentReport(results: any, outputDir: string): Promise<void> {
  const report = {
    title: 'Department Misclassification Report',
    generated_at: new Date().toISOString(),
    departments: results.department_risks || []
  };

  const filePath = path.join(outputDir, 'department_report.json');
  fs.writeFileSync(filePath, JSON.stringify(report, null, 2));

  if (results.department_risks) {
    console.log('\n--- Department Risk Summary ---\n');
    results.department_risks.forEach((dept: any, i: number) => {
      const riskScore = dept.avg_risk_score ?? dept.risk_score ?? 0;
      const misclassRate = (dept.misclassification_rate ?? 0) * 100;
      console.log(`${i + 1}. ${dept.department}: risk=${riskScore.toFixed(2)}, misclass=${misclassRate.toFixed(2)}%`);
    });
  }
}

export async function generateDoctorReport(results: any, outputDir: string): Promise<void> {
  const report = {
    title: 'Doctor Misclassification Report',
    generated_at: new Date().toISOString(),
    doctors: results.doctor_risks || []
  };

  const filePath = path.join(outputDir, 'doctor_report.json');
  fs.writeFileSync(filePath, JSON.stringify(report, null, 2));

  if (results.doctor_risks) {
    console.log('\n--- Doctor Risk Summary ---\n');
    results.doctor_risks.slice(0, 10).forEach((doc: any, i: number) => {
      const riskScore = doc.avg_risk_score ?? doc.risk_score ?? 0;
      const cases = doc.misclassification_count ?? doc.cases ?? 0;
      console.log(`${i + 1}. ${doc.doctor} (${doc.department}): risk=${riskScore.toFixed(2)}, cases=${cases}`);
    });
  }
}

export async function generateCorrectionReport(results: any, outputDir: string): Promise<void> {
  const report = {
    title: 'Correction Suggestions Report',
    generated_at: new Date().toISOString(),
    suggestions: results.correction_suggestions || []
  };

  const filePath = path.join(outputDir, 'correction_report.json');
  fs.writeFileSync(filePath, JSON.stringify(report, null, 2));

  if (results.correction_suggestions) {
    console.log('\n--- Correction Suggestions ---\n');
    results.correction_suggestions.forEach((suggestion: any, i: number) => {
      console.log(`${i + 1}. [${suggestion.type}] ${suggestion.description}`);
      console.log(`   Action: ${suggestion.action}`);
      console.log();
    });
  }
}

export async function exportJson(data: any, filePath: string): Promise<void> {
  fs.writeFileSync(filePath, JSON.stringify(data, null, 2));
}

export async function exportTable(data: any[], filePath: string): Promise<void> {
  const headers = Object.keys(data[0] || {});
  const rows = data.map(row => headers.map(h => String(row[h] ?? '')).join('|'));
  const separator = headers.map(() => '---').join('|');

  const content = [headers.join('|'), separator, ...rows].join('\n');
  fs.writeFileSync(filePath, content);
}