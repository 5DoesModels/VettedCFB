# Question 2 inside development folds: does signing-school level belong in the expectation?
from cv_round3 import *
P = 'cr(pctf, df=6) + unr + ph + nonhs'
MQ = {'A_current': MODELS['A_current'], 'H6_pct_noFE': lambda: GLM(P, yearfe=False),
      'Q2_H6_level': lambda: GLM(P + ' + power + g5', yearfe=False),
      'Q2_H6_level_x_pct': lambda: GLM(P + ' + power + g5 + power:pc + g5:pc', yearfe=False)}
run(MQ, 'q2')
