import re,os,sys; sys.path.insert(0,'scan/tools'); import walk_graph as G
s=open('scan/tools/walk_graph.py').read(); a=s.index('    was = os.environ.get("TUNE_OLD"); os.environ["TUNE_OLD"]'); b=s.index('    # e. THE NEXT NIGHTS')
import textwrap; exec(textwrap.dedent(s[a:b]), vars(G)); print('d, d2 ok', os.environ.get('TUNE_OLD'))
