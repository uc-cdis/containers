# /home/jovyan/.local/share/jupyter/kernels/nbstata/nbstata_wrapper.py
import os, sys

HOME = "/home/jovyan"
PD_LIC = os.path.join(HOME, "pd", "stata.lic")
LINK_PATH = os.path.join(HOME, "stata.lic")
LINK_TARGET = "./pd/stata.lic"  # relative to HOME, same as jupyterlab-generic

LIC_PATHS = [
    PD_LIC
]
MESSAGE = "License required; upload your stata.lic file to /pd and restart kernel"

# TODO remove this block if the generic container is changed to always create
# the symbolic link, even if ~/pd/stata.lic is missing.
# https://github.com/uc-cdis/containers/blob/80823e349068bef3d2d49110c08de9baf38edd4c/jupyterlab-generic/jupyterlab-start.sh#L23-L26
def check_license_link():
    """
    Create symbolic link ~/stata.lic -> ./pd/stata.lic
    if the license exists but the link is missing.
    """
    if not os.path.isfile(PD_LIC):
        return
    try:
        if os.path.islink(LINK_PATH):
            if os.path.exists(LINK_PATH):
                return  # link already exists and resolves
            os.remove(LINK_PATH)  # broken symlink; replace it
        elif os.path.exists(LINK_PATH):
            return  # a real file is already there; don't overwrite it
        os.symlink(LINK_TARGET, LINK_PATH)
    except OSError as e:
        print(f"Could not create license link {LINK_PATH}: {e}", file=sys.stderr)


check_license_link()

if any(os.path.exists(p) for p in LIC_PATHS):
    from nbstata.kernel import PyStataKernel
    kernel_class = PyStataKernel
else:
    from ipykernel.kernelbase import Kernel

    class NoLicenseKernel(Kernel):
        implementation = "nbstata-nolicense"
        implementation_version = "0.1"
        language = "stata"
        language_version = "0"
        language_info = {"name": "stata", "mimetype": "text/x-stata", "file_extension": ".do"}
        banner = "Stata (license missing)"

        def do_execute(self, code, silent, store_history=True,
                       user_expressions=None, allow_stdin=False, **kwargs):
            if not silent:
                self.send_response(self.iopub_socket, "stream",
                                   {"name": "stderr", "text": MESSAGE + "\n"})
                # Pop-up
                self.send_response(self.iopub_socket, "display_data", {
                    "data": {
                        "application/javascript": f"alert({MESSAGE!r});",
                        "text/plain": MESSAGE,
                    },
                    "metadata": {},
                })
            return {"status": "error", "execution_count": self.execution_count,
                    "ename": "LicenseError", "evalue": MESSAGE, "traceback": [MESSAGE]}

    kernel_class = NoLicenseKernel

from ipykernel.kernelapp import IPKernelApp
IPKernelApp.launch_instance(kernel_class=kernel_class)
