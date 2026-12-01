# Software Quality Assurance Final Project

**Name:** Cameron Tobias  cat0109@auburn.edu
**Team:** Weagle  
**Course:** COMP 5710  
**Semester:** Fall 2026

## 1. Project Overview

The goal of this project was to take an existing Python application and improve its software quality assurance process. I did this by adding automated fuzz testing, forensic logging, and continuous integration through GitHub Actions.

I completed this project individually. I started by extracting the original project files, setting up a public GitHub repository, and installing the dependencies needed to run the application. Once the environment was set up, I began working on the three main requirements of the project.

## 2. Project Completion

I successfully implemented and tested all three major technical requirements of the project.

| Requirement | Status |
|---|---|
| Extract original project | Complete |
| Create public GitHub repository | Complete |
| Register team | Pending |
| Create team README | Pending |
| Fuzz 10 Python methods | Complete |
| Add forensics to 10 Python methods | Complete |
| Implement continuous integration | Complete |
| Write final report | Complete |

## 3. Fuzz Testing

For the fuzz testing portion of the project, I created a file called `fuzz.py`. I decided to focus on 10 methods within `parser.py` since these methods are responsible for processing YAML files and working with different types of data.

The script generates random strings, numbers, dictionaries, and different YAML structures. Some of the YAML inputs are valid, while others are intentionally incomplete or unusual. This allowed me to see how the methods responded to different situations instead of only testing them with normal inputs.

The 10 methods I selected were:

1. checkIfWeirdYAML
2. keyMiner
3. getKeyRecursively
4. getValuesRecursively
5. checkIfValidK8SYaml
6. getValsFromKey
7. checkIfValidHelm
8. readYAMLAsStr
9. checkParseError
10. loadMultiYAML

Each method was tested 100 times, giving me a total of 1,000 test cases. I also used a random seed of 42 so that the generated inputs could be reproduced.

### Fuzz Testing Results

| Measurement | Result |
|---|---:|
| Methods tested | 10 |
| Total test cases | 1,000 |
| Passed tests | 870 |
| Potential bug occurrences | 130 |
| Pass rate | 87% |

![Fuzz Testing Results](screenshots/fuzzing.png)

### Bugs Discovered

After running the fuzzing script, I found several issues within the original application.

| Method | Error | Occurrences |
|---|---|---:|
| getKeyRecursively | AssertionError | 100 |
| checkIfValidK8SYaml | IndexError | 10 |
| checkIfValidK8SYaml | TypeError | 10 |
| loadMultiYAML | TypeError | 10 |

The most common issue was with `getKeyRecursively`. This method did not return the expected nesting depths when working with dictionaries that contained multiple nested sections.

Another issue occurred when the application attempted to process an empty YAML list. This resulted in an IndexError because the program attempted to access an element that did not exist.

The TypeErrors were related to how the application handled certain YAML key types, such as floating-point keys.

Although the script reported 130 potential bug occurrences, this does not mean that there were 130 different bugs. Many of the same issues occurred multiple times throughout testing.

The results were automatically saved to `fuzz_results.json` so that the findings could be reviewed later.

## 4. Forensics

For the forensic portion of the project, I created a file called `forensics.py`. Instead of writing separate logging code for every method, I created a reusable decorator that could be applied to multiple methods.

I then modified the same 10 methods in `parser.py` by adding the `@forensic_log` decorator above each method.

The forensic logs record the method name, timestamp, process ID, argument types, return type, execution status, execution time, and any exceptions that occur.

I also made sure that the logging system could handle generator functions since one of the selected methods uses a generator.

After running the fuzzing script again, I checked the forensic logs to make sure all 10 methods were being recorded.

### Forensic Results

| Method | Logged Executions |
|---|---:|
| checkIfWeirdYAML | 100 |
| keyMiner | 500 |
| getKeyRecursively | 380 |
| getValuesRecursively | 680 |
| checkParseError | 280 |
| loadMultiYAML | 200 |
| checkIfValidK8SYaml | 100 |
| getValsFromKey | 300 |
| checkIfValidHelm | 100 |
| readYAMLAsStr | 100 |
| Total | 2,740 |

![Forensic Logging Results](screenshots/forensics.png)

Some methods had more than 100 logged executions because they were called by other methods or used recursion.

The logs were able to capture both successful method executions and errors. All of the information was saved to `forensics.jsonl`, which makes it easier to go back and investigate what happened during testing.

I chose not to record the actual argument values in the forensic logs because the application may work with sensitive configuration information.

## 5. Continuous Integration

The final major requirement was to integrate continuous integration using GitHub Actions.

The original project already contained a GitHub Actions workflow, but it was not configured to run on my main branch or execute the new fuzzing script. I updated the workflow to include the new software quality assurance activities.

The workflow automatically performs the following tasks:

- Sets up Python 3.11.
- Installs the required dependencies.
- Installs yq.
- Checks the Python files for syntax errors.
- Runs the fuzzing script.
- Verifies that all 10 methods were tested.
- Verifies that all 10 methods generated forensic logs.
- Runs the original unit tests.
- Uploads the results as downloadable artifacts.

After pushing my changes to GitHub, the workflow automatically started and successfully completed in 22 seconds.

![GitHub Actions Summary](screenshots/ci-summary.png)

![GitHub Actions Workflow Steps](screenshots/ci-steps.png)

The workflow also generated an artifact called `Weagle-SQA-Results`. This contains the fuzzing results, forensic logs, and original unit test results.

This allows someone to review the results directly through GitHub without having to run the application on their own computer.

## 6. Challenges Encountered

One of the biggest challenges I encountered was getting the original application to run properly. Some of the original dependencies were not compatible with my installed version of Python, so I created a virtual environment using Python 3.11.

I also encountered problems with the original unit tests. When I first ran the tests, there were 93 errors and one failure out of 166 tests. After installing yq, the number of errors decreased to 65, with one failure remaining.

Many of the remaining errors were caused by hardcoded file paths that did not exist on my computer. Other issues included inconsistent return values, missing dictionary keys, and an undefined module reference.

Since these issues existed before I added my software quality assurance activities, I configured the original unit test step to be non-blocking in GitHub Actions. The errors are still recorded, but they do not prevent the new fuzzing and forensic activities from running.

The successful GitHub Actions workflow does not mean that every original unit test passed. It means that the new quality assurance pipeline was able to execute and generate the required results.

## 7. How to Identify My Implementation

The main files that I created or modified during this project are listed below.

| File | Description |
|---|---|
| fuzz.py | Contains the automated fuzz testing implementation |
| forensics.py | Contains the forensic logging implementation |
| parser.py | Contains the 10 methods modified for forensic logging |
| .github/workflows/python.build.yml | Contains the continuous integration configuration |
| fuzz_results.json | Generated fuzz testing results |
| forensics.jsonl | Generated forensic logs |
| unit_test_results.txt | Original unit test results generated by GitHub Actions |
| SQA-REPO.md | Final project report |

The forensic changes can be found by searching for `@forensic_log` within `parser.py`.

The generated results can also be found in the artifacts section of the GitHub Actions workflow.

## 8. How to Replicate My Work

The project can be replicated by cloning my public GitHub repository.

    git clone https://github.com/Ctobias395/Weagle-FALL2026-SQA.git

Next, navigate into the project directory.

    cd Weagle-FALL2026-SQA

Using Python 3.11, install the necessary dependencies.

    python -m pip install ruamel.yaml==0.17.21 PyYAML requests pandas numpy

Once the dependencies are installed, run the fuzzing script.

    python fuzz.py

This will automatically execute the 1,000 test cases and generate the fuzzing results and forensic logs.

To view the last five forensic records on Windows, run:

    Get-Content forensics.jsonl -Tail 5

The continuous integration process can be replicated by going to the Actions tab in the GitHub repository, selecting the Weagle SQA Continuous Integration workflow, and clicking Run workflow.

Once the workflow finishes, the results can be downloaded from the Weagle-SQA-Results artifact.

## 9. Lessons Learned

I learned that fuzz testing can help uncover bugs that might not be found when only testing an application with normal inputs. I also learned how forensic logging makes it easier to understand what happened within a program when an error occurs. Finally, I learned how GitHub Actions can automate the testing process and reduce the amount of manual work needed to test software after making changes.

## 10. Conclusion

Overall, this project gave me experience applying software quality assurance practices to an existing application. I was able to test 10 methods through automated fuzzing, integrate forensic logging into those methods, and connect both activities to GitHub Actions.

The project identified several issues within the original application and created a repeatable process for testing and recording future results. All three major technical requirements were successfully implemented and executed.