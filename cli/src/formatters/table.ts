import chalk from 'chalk';

export interface TableOptions {
  colored?: boolean;
  bordered?: boolean;
}

export class TableFormatter {
  private options: TableOptions;

  constructor(options: TableOptions = { colored: true, bordered: true }) {
    this.options = options;
  }

  formatRiskTable(data: Array<{name: string; risk_score: number; misclassification_rate: number}>, title?: string): string {
    const lines: string[] = [];

    if (title) {
      lines.push(`\n=== ${title} ===\n`);
    }

    if (this.options.bordered) {
      lines.push('┌────────────────────────────────────────────────┐');
      lines.push('│ #   │ Name                │ Risk    │ Rate   │');
      lines.push('├─────┼────────────────────┼─────────┼────────┤');
    } else {
      lines.push('#   | Name                | Risk    | Rate   ');
      lines.push('----|--------------------|---------|--------');
    }

    data.forEach((item, i) => {
      const riskColor = item.risk_score > 0.7 ? 'red' : item.risk_score > 0.4 ? 'yellow' : 'green';
      const riskStr = `${(item.risk_score * 100).toFixed(1)}%`;
      const rateStr = `${(item.misclassification_rate * 100).toFixed(2)}%`;

      if (this.options.bordered) {
        const riskColored = this.options.colored ? (chalk as any)[riskColor](riskStr) : riskStr;
        lines.push(`│ ${String(i + 1).padStart(3)} │ ${item.name.padEnd(18)} │ ${riskColored.padStart(7)} │ ${rateStr.padStart(6)} │`);
      } else {
        lines.push(`${String(i + 1).padStart(3)} | ${item.name.padEnd(18)} | ${riskStr.padStart(7)} | ${rateStr.padStart(6)}`);
      }
    });

    if (this.options.bordered) {
      lines.push('└────────────────────────────────────────────────┘');
    }

    return lines.join('\n');
  }

  formatCorrectionTable(data: Array<{type: string; description: string; action: string}>, title?: string): string {
    const lines: string[] = [];

    if (title) {
      lines.push(`\n=== ${title} ===\n`);
    }

    data.forEach((item, i) => {
      lines.push(`\n[${i + 1}] ${item.type}`);
      lines.push(`    Problem: ${item.description}`);
      lines.push(`    Action: ${item.action}`);
    });

    return lines.join('\n');
  }

  formatSummaryTable(data: {total_records?: number; boundary_cases?: number; misclassification_rate?: number}): string {
    const lines: string[] = [];

    lines.push('\n========== Analysis Summary ==========\n');
    lines.push(`  Total Records:     ${data.total_records ?? 0}`);
    lines.push(`  Boundary Cases:     ${data.boundary_cases ?? 0}`);
    lines.push(`  Misclass Rate:      ${((data.misclassification_rate ?? 0) * 100).toFixed(2)}%`);

    return lines.join('\n');
  }

  formatBoundaryCasesTable(data: Array<{patient_id: string; error_type: string; expected_drg: string; actual_drg: string}>): string {
    const lines: string[] = [];

    lines.push('\n========== Boundary Cases ==========\n');

    if (this.options.bordered) {
      lines.push('┌──────────────┬─────────────────────┬─────────┬─────────┐');
      lines.push('│ Patient ID   │ Error Type          │ Expected│ Actual  │');
      lines.push('├──────────────┼─────────────────────┼─────────┼────────┤');
    }

    data.slice(0, 20).forEach(item => {
      if (this.options.bordered) {
        lines.push(`│ ${String(item.patient_id).padEnd(12)} │ ${item.error_type.padEnd(19)} │ ${item.expected_drg.padEnd(7)} │ ${item.actual_drg.padEnd(7)} │`);
      } else {
        lines.push(`${item.patient_id} | ${item.error_type} | ${item.expected_drg} | ${item.actual_drg}`);
      }
    });

    if (this.options.bordered) {
      lines.push('└──────────────┴─────────────────────┴─────────┴─────────┘');
    }

    return lines.join('\n');
  }
}

export const tableFormatter = new TableFormatter();