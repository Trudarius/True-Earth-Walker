#Blender_GPU Recovery Steps 1 - 6


chrome://flags/#crostini-gpu-support → Enabled

sudo usermod -a -G video $USER · sudo usermod -a -G render $USER

sudo ln -s /opt/google/cros-containers/bin/sommelier.elf /usr/bin/

vmc stop termina → vmc start termina --enable-gpu

systemctl --user restart sommelier@0.service sommelier-x@0.service

Verify: glxinfo -B | grep "OpenGL renderer" → expect virgl (Mesa Intel(R) HD Graphics 500)
