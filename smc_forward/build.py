import sys
tpl = open("/home/user/OFTC/smc_forward/template.html").read()
data = open(sys.argv[1]).read()
open(sys.argv[2], "w").write(tpl.replace("/*DATA*/null", data))
