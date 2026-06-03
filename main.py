import argparse
from parser import parse_log_file
from classifier import classify_errors
from reporter import generate_reports 
import os 
import sys



def main(): 
    parser = argparse.ArgumentParser(description="Ai Powered Log Analyzer and Rca Report Generator ")
    parser.add_argument("--input", required= True, help= "Path to input .log file ")
    parser.add_argument("--output", required= True, help= "Path to output  .md file ")
    args = parser.parse_args() 
    
    
    
    print(f"Analyzing {args.input}.. ")
    

    if not os.path.exists(args.input):
        print(f"Error: input file not found: {args.input}")
        sys.exit(1)

    if os.path.getsize(args.input) == 0:
        print(f"Error: input file is empty: {args.input}")
        sys.exit(1)
    print(f"Analyzing {args.input}...")
    
    
    
    parsed_data = parse_log_file(args.input)
    error_groups = classify_errors(parsed_data)
    json_path = generate_reports(error_groups, args.output, parsed_data)
    
    
    if not error_groups:
         print("No errors are found ")
        
    print(f"Markdown report generated at {args.output}")
    print(f"JSON summary generated at {json_path}")
    

if __name__ == "__main__": 
    main()
