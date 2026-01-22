import argparse
import os
from shutil import copy
from logger import log


def generate_template(project=False, workflow=False, target=os.getcwd()):
    if target is None:
        log.warning("No target folder specified, the templates will be generated in the PWD")
        target = os.getcwd()

    if project:
        log.info("Generating Project template at \""+target+"\"")
        copy("templates/project.yaml", target)
    if workflow:
        log.info("Generating Workflow template at \""+target+"\"")
        copy("templates/workflow.yaml", target)

    if not project and not workflow:
        log.warning("Neither project nor workflow selected. Run again with those options to produce the templates.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-p", "--project", action='store_true',
                        help="If present generate a project template")
    parser.add_argument("-w", "--workflow", action='store_true',
                        help="If present generate a workflow template")
    parser.add_argument("-t", "--target", type=str,
                        help="The target location where the templates will be generated.")

    args = parser.parse_args()

    generate_template(args.project, args.workflow, args.target)


if __name__ == "__main__":
    main()
