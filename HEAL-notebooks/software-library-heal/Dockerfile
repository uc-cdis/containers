FROM quay.io/cdis/jupyterlab-generic:feat_add-nbstata-wrapper
# Test the nbstata-wrapper branch

# System packages needed for HEAL notebooks pull but not in jupyterlab-generic
USER root
RUN dnf install -y wget && \
    dnf clean all

USER $NB_USER

# Welcome notebook for this container
COPY heal-welcome-wsl.ipynb $HOME/

# packages for welcome notebook that are not in jupyterlab-generic
RUN python3.14 -m pip install --user ipywidgets

# the start script comes from jupyterlab-generic
CMD ["/jupyterlab-start.sh"]
