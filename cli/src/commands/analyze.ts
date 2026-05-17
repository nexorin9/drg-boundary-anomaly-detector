import { spawn } from 'child_process';
import * as path from 'path';

interface AnalyzeOptions {
  verbose: boolean;
  output: string;
  args: string[];
}

export async function analyzeCommand(options: AnalyzeOptions): Promise<void> {
  const dataDir = options.args.find(arg => !arg.startsWith('-')) || './data';

  if (options.verbose) {
    console.log('[DEBUG] Running Python engine analysis...');
    console.log(`[DEBUG] Data directory: ${dataDir}`);
  }

  // Call Python engine via spawn
  const pythonScript = path.join(__dirname, '..', '..', '..', 'src', 'cli.py');
  const args = [
    pythonScript,
    'analyze',
    '--data', dataDir,
    ...(options.output ? ['--output', options.output] : []),
    ...(options.verbose ? ['--verbose'] : [])
  ];

  return new Promise((resolve, reject) => {
    const proc = spawn('python', args, { stdio: 'pipe' });

    let stdout = '';
    let stderr = '';

    proc.stdout?.on('data', (data) => {
      const output = data.toString();
      stdout += output;
      process.stdout.write(output);
    });

    proc.stderr?.on('data', (data) => {
      stderr += data.toString();
      if (options.verbose) {
        process.stderr.write(data.toString());
      }
    });

    proc.on('close', (code) => {
      if (code === 0) {
        resolve();
      } else {
        reject(new Error(`Python engine exited with code ${code}: ${stderr}`));
      }
    });

    proc.on('error', (err) => {
      reject(err);
    });
  });
}

export function parsePythonOutput(output: string): any {
  try {
    const lines = output.trim().split('\n');
    const jsonLines = lines.filter(line => line.trim().startsWith('{'));
    if (jsonLines.length > 0) {
      return JSON.parse(jsonLines.join(''));
    }
    return null;
  } catch {
    return null;
  }
}

export function displaySummary(data: any): void {
  console.log('\n========== Analysis Summary ==========\n');
  if (data.summary) {
    console.log(`Total records: ${data.summary.total_records || 0}`);
    console.log(`Boundary cases: ${data.summary.boundary_cases || 0}`);
    console.log(`Misclassification rate: ${((data.summary.misclassification_rate || 0) * 100).toFixed(2)}%`);
  }
}

export function displayTopRisks(data: any, count: number = 10): void {
  console.log('\n========== Top Risk Departments ==========\n');
  if (data.department_risks) {
    data.department_risks.slice(0, count).forEach((dept: any, i: number) => {
      console.log(`${i + 1}. ${dept.name}: ${dept.risk_score.toFixed(2)} (${dept.misclassification_rate.toFixed(2)}% misclass)`);
    });
  }
}