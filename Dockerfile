FROM continuumio/miniforge3

COPY docker/docker_environment.yaml .
ENV PGDB_HOME=/pgdb

WORKDIR /polyglotdb

RUN mkdir -p /pgdb

# Install praat
RUN wget https://www.fon.hum.uva.nl/praat/praat6439_linux-intel64-barren.tar.gz \
&& tar -xvzf praat6417_linux-intel64-barren.tar.gz \
&& mkdir /pgdb/tools \
&& mv praat_barren /pgdb/tools/praat \
&& rm praat6417_linux-intel64-barren.tar.gz

ENV praat=/pgdb/tools/praat

COPY docker/config.ini /pgdb/config.ini

# Create a new conda environment named polyglotdb
RUN mamba env create -n polyglotdb -f docker_environment.yaml && mamba clean -afy

# Make sure bash is the default shell
SHELL ["/bin/bash", "-c"]

# Set entrypoint to activate the environment and launch an interactive shell
ENTRYPOINT ["/bin/bash", "-c", "source /opt/conda/etc/profile.d/conda.sh && conda activate polyglotdb && exec bash"]
