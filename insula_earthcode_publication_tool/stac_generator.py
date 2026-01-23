import argparse
import os

from insula_earthcode_publication_tool import project_generator, workflow_generator
from insula_earthcode_publication_tool.logger import log


def generate_stac(project=None, workflow=None, target=os.getcwd()):
    """
    Generates the requested STAC json files at the desired target directory.
    If the folder does not exist it will be created.
    If no folder is specified the PWD where the program is run will be selected.

    :param project: Path to the Project YAML template, if empty no Project STAC will be generated
    :param workflow: Path to the Workflow YAML template, if empty no Workflow STAC will be generated
    :param target: target directory where the templates will be generated.
    """
    if target is None:
        log.warning("No target folder specified, the STAC jsons will be generated in the PWD")
        target = os.getcwd()

    if project is not None:
        log.info("Generating Project STAC json at \"" + target + "\"")
        project_generator.analyze_template_and_create_project_stac(project, target)
    if workflow is not None:
        log.info("Generating Workflow STAC json at \"" + target + "\"")
        workflow_generator.analyze_template_and_create_workflow_stac(workflow, target)

    if project is None and workflow is None:
        log.warning("Neither project nor workflow selected. Run again with those options to produce the STAC jsons.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-p", "--project", type=str,
                        help="Project YAML template")
    parser.add_argument("-w", "--workflow", type=str,
                        help="Workflow YAML template")
    parser.add_argument("-t", "--target", type=str,
                        help="The target location where the STAC jsons will be created.")

    args = parser.parse_args()

    generate_stac(args.project, args.workflow, args.target)


if __name__ == "__main__":
    main()
