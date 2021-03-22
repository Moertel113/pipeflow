import setuptools

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setuptools.setup(
    name="pipeflow",
    version="0.0",
    author="Hendrik Berg",
    author_email="h.berg@campus.tu-berlin.de",
    description="a program to calculate pressure losses in a pipe network",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://git.tu-berlin.de/hendrikberg/pipeflow",
    project_urls={
        "Bug Tracker": "https://git.tu-berlin.de/hendrikberg/pipeflow/-/issues",
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: GNU General Public License v3 (GPLv3)",
        "Operating System :: OS Independent",
    ],
    package_dir={"": "src"},
    packages=setuptools.find_packages(where="src"),
    python_requires=">=3.9",
)