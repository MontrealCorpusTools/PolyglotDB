FROM condaforge/miniforge3

COPY ./docker/docker_environment.yml .
ENV PGDB_HOME=/pgdb

RUN mkdir -p /pgdb

# Install praat
RUN wget https://github.com/praat/praat/releases/download/v6.4.30/praat6430_linux-intel64.tar.gz \
&& tar -xvzf praat6430_linux-intel64.tar.gz \
&& mkdir /pgdb/tools \
&& mv praat /pgdb/tools/praat \
&& rm praat6430_linux-intel64.tar.gz

ENV praat=/pgdb/tools/praat

COPY . /pkg
# Create a new conda environment named polyglotdb
RUN mamba env create -n polyglotdb -f docker_environment.yml && mamba clean -afy
RUN conda run -n polyglotdb python -m pip install --no-deps /pkg

RUN conda run -n polyglotdb pgdb install -q

RUN echo "source /opt/conda/etc/profile.d/conda.sh && conda activate polyglotdb && pgdb start" > ~/.bashrc
