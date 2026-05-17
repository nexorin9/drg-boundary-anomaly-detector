import chalk from 'chalk';

// Color scheme for risk levels
export const Colors = {
  // Risk levels
  highRisk: chalk.red,
  mediumRisk: chalk.yellow,
  lowRisk: chalk.green,

  // General colors
  title: chalk.bold.blue,
  header: chalk.bold.cyan,
  success: chalk.green,
  warning: chalk.yellow,
  error: chalk.red,
  info: chalk.cyan,

  // Data formatting
  bold: chalk.bold,
  dim: chalk.dim,
  underline: chalk.underline,

  // Table-specific
  tableBorder: chalk.dim.gray,
  tableHeader: chalk.bold.white,
  tableRow: chalk.white,
  tableAltRow: chalk.dim,
};

// Helper functions
export function colorRisk(score: number): string {
  if (score > 0.7) return Colors.highRisk(`HIGH (${(score * 100).toFixed(1)}%)`);
  if (score > 0.4) return Colors.mediumRisk(`MED (${(score * 100).toFixed(1)}%)`);
  return Colors.lowRisk(`LOW (${(score * 100).toFixed(1)}%)`);
}

export function colorStatus(status: string): string {
  switch (status.toLowerCase()) {
    case 'success':
    case 'complete':
      return Colors.success('✓');
    case 'warning':
      return Colors.warning('⚠');
    case 'error':
      return Colors.error('✗');
    default:
      return Colors.info('●');
  }
}

export function formatHeader(text: string): string {
  return Colors.title(`\n=== ${text} ===\n`);
}

export function formatSection(text: string): string {
  return Colors.header(`\n--- ${text} ---\n`);
}

// Border characters for tables (cross-platform)
export const TableChars = {
  topLeft: '┌',
  topRight: '┐',
  bottomLeft: '└',
  bottomRight: '┘',
  horizontal: '─',
  vertical: '│',
  cross: '┼',
};

export function createBorder(columns: number[], width: number): string[] {
  const lines: string[] = [];
  const topLine = TableChars.topLeft + columns.map(w => TableChars.horizontal.repeat(w)).join(TableChars.cross) + TableChars.topRight;
  const bottomLine = TableChars.bottomLeft + columns.map(w => TableChars.horizontal.repeat(w)).join(TableChars.cross) + TableChars.bottomRight;

  lines.push(topLine);
  lines.push(bottomLine);
  return lines;
}