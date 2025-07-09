#!/usr/bin/env python3
"""
Script per avviare l'applicazione localmente
"""
import os
import sys
import subprocess

def main():
    print("🚀 Avvio Pokemon Card Monitor...")
    
    # Cambia directory nel backend
    os.chdir("backend")
    
    # Installa le dipendenze se non sono già installate
    print("📦 Controllo dipendenze...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
        print("✅ Dipendenze installate")
    except subprocess.CalledProcessError:
        print("❌ Errore nell'installazione delle dipendenze")
        return
    
    # Avvia l'applicazione
    print("🌐 Avvio server...")
    try:
        subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "app.main:app", 
            "--host", "0.0.0.0", 
            "--port", "8000", 
            "--reload"
        ])
    except KeyboardInterrupt:
        print("\n👋 Server fermato")

if __name__ == "__main__":
    main() 