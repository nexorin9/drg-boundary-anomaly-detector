#!/usr/bin/env node

interface CliOptions {
  verbose: boolean;
  output: string;
  command: string;
  args: string[];
}

function parseArgs(argv: string[]): CliOptions {
  const options: CliOptions = {
    verbose: false,
    output: '',
    command: '',
    args: [],
  };

  let i = 0;
  while (i < argv.length) {
    const arg = argv[i];

    if (arg === '--verbose' || arg === '-v') {
      options.verbose = true;
      i++;
    } else if (arg === '--output' || arg === '-o') {
      options.output = argv[i + 1] || '';
      i += 2;
    } else if (arg === 'analyze' || arg === 'report') {
      options.command = arg;
      options.args = argv.slice(i + 1);
      break;
    } else if (!arg.startsWith('-')) {
      options.command = arg;
      options.args = argv.slice(i + 1);
      break;
    } else {
      i++;
    }
  }

  return options;
}

function showHelp(): void {
  console.log(`
DRG Boundary Anomaly Detector CLI

Usage:
  drg-cli <command> [options]

Commands:
  analyze   Run full analysis on medical records
  report    Generate analysis reports

Options:
  --verbose, -v    Show detailed output
  --output, -o     Specify output directory
  --help, -h       Show this help message

Examples:
  drg-cli analyze --data ./data
  drg-cli report --output ./output
  `);
}

async function main() {
  const argv = process.argv.slice(2);

  if (argv.length === 0 || argv[0] === 'help' || argv[0] === '--help' || argv[0] === '-h') {
    showHelp();
    process.exit(0);
  }

  const options = parseArgs(argv);

  if (!options.command) {
    console.error('Error: No command specified');
    showHelp();
    process.exit(1);
  }

  if (options.verbose) {
    console.log(`[DEBUG] Command: ${options.command}`);
    console.log(`[DEBUG] Output: ${options.output || '(default)'}`);
    console.log(`[DEBUG] Args: ${options.args.join(', ') || '(none)'}`);
  }

  try {
    if (options.command === 'analyze') {
      const { analyzeCommand } = await import('./commands/analyze.js');
      await analyzeCommand(options);
    } else if (options.command === 'report') {
      const { reportCommand } = await import('./commands/report.js');
      await reportCommand(options);
    } else {
      console.error(`Error: Unknown command "${options.command}"`);
      showHelp();
      process.exit(1);
    }
  } catch (error) {
    console.error('Error:', error instanceof Error ? error.message : String(error));
    if (options.verbose) {
      console.error(error);
    }
    process.exit(1);
  }
}

main().catch((error) => {
  console.error('Fatal error:', error);
  process.exit(1);
});