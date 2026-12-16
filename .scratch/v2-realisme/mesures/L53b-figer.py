"""Fige les instants 110 et 479 de l'échantillon d'intégration (moteur courant) dans un fichier."""
import os, pickle, sys
sys.path.insert(0, os.getcwd())
from tests.test_attribut_99_contre_11 import INTEGRATION_SEEDS, instants
blobs = instants(INTEGRATION_SEEDS)
print(len(blobs), "instants")
pickle.dump({i: blobs[i] for i in (110, 479)}, open(sys.argv[1], "wb"))
