from pipeline import clean_and_qc, analysis
if __name__ == '__main__': s,c,t=clean_and_qc(); analysis(s,c,t); print('Exploratory outputs completed.')
