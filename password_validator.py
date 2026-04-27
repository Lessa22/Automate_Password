import tkinter as tk
from tkinter import ttk
from enum import Enum

class State(Enum):
    """États de l'automate"""
    START = "Début"
    HAS_LENGTH = "Longueur OK"
    HAS_UPPER = "Majuscule OK"
    HAS_DIGIT = "Chiffre OK"
    HAS_SPECIAL = "Spécial OK"
    VALID = "Valide ✓"
    INVALID = "Invalide ✗"

class PasswordAutomaton:
    """Automate fini déterministe pour valider un mot de passe"""
    
    def __init__(self):
        self.reset()
    
    def reset(self):
        """Réinitialiser l'automate"""
        self.current_state = State.START
        self.checks = {
            'length': False,
            'upper': False,
            'digit': False,
            'special': False,
            'no_space': True
        }
    
    def process(self, password):
        """Traiter le mot de passe caractère par caractère"""
        self.reset()
        
        if not password:
            return self.current_state
        
        # Vérifier la longueur
        if len(password) >= 8:
            self.checks['length'] = True
        
        # Parcourir chaque caractère
        for char in password:
            if char.isupper():
                self.checks['upper'] = True
            if char.isdigit():
                self.checks['digit'] = True
            if char in "!@#$%^&*()_+-=[]{}|;:,.<>?":
                self.checks['special'] = True
            if char.isspace():
                self.checks['no_space'] = False
        
        # Déterminer l'état final
        if all(self.checks.values()):
            self.current_state = State.VALID
        elif not self.checks['no_space']:
            self.current_state = State.INVALID
        else:
            self.current_state = State.START
        
        return self.current_state
    
    def get_missing_requirements(self):
        """Retourner les exigences manquantes"""
        missing = []
        if not self.checks['length']:
            missing.append("• Minimum 8 caractères")
        if not self.checks['upper']:
            missing.append("• Au moins 1 majuscule (A-Z)")
        if not self.checks['digit']:
            missing.append("• Au moins 1 chiffre (0-9)")
        if not self.checks['special']:
            missing.append("• Au moins 1 caractère spécial (!@#$...)")
        if not self.checks['no_space']:
            missing.append("• Pas d'espaces")
        return missing

class PasswordValidatorGUI:
    """Interface graphique pour l'automate"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Automate de validation de mot de passe - Projet Math Discrètes")
        self.root.geometry("700x550")
        self.root.configure(bg='#2c3e50')
        
        self.automaton = PasswordAutomaton()
        self.setup_ui()
    
    def setup_ui(self):
        """Créer l'interface utilisateur"""
        
        # Titre
        title = tk.Label(
            self.root,
            text="🔐 Validateur de Mot de Passe",
            font=('Arial', 24, 'bold'),
            bg='#2c3e50',
            fg='#ecf0f1'
        )
        title.pack(pady=20)
        
        # Sous-titre
        subtitle = tk.Label(
            self.root,
            text="Automate Fini Déterministe (DFA)",
            font=('Arial', 12),
            bg='#2c3e50',
            fg='#bdc3c7'
        )
        subtitle.pack(pady=5)
        
        # Frame pour le mot de passe
        input_frame = tk.Frame(self.root, bg='#2c3e50')
        input_frame.pack(pady=20, padx=40, fill='x')
        
        tk.Label(
            input_frame,
            text="Mot de passe :",
            font=('Arial', 12),
            bg='#2c3e50',
            fg='#ecf0f1'
        ).pack(anchor='w')
        
        self.password_var = tk.StringVar()
        self.password_var.trace('w', self.on_password_change)
        
        self.password_entry = tk.Entry(
            input_frame,
            textvariable=self.password_var,
            font=('Arial', 14),
            show='•',
            bg='#34495e',
            fg='#ecf0f1',
            insertbackground='#ecf0f1'
        )
        self.password_entry.pack(fill='x', pady=5)
        
        # Bouton pour montrer/cacher
        self.show_password = tk.BooleanVar()
        tk.Checkbutton(
            input_frame,
            text="Afficher le mot de passe",
            variable=self.show_password,
            command=self.toggle_password,
            bg='#2c3e50',
            fg='#ecf0f1',
            selectcolor='#34495e',
            activebackground='#2c3e50',
            activeforeground='#ecf0f1'
        ).pack(anchor='w')
        
        # État actuel
        self.state_label = tk.Label(
            self.root,
            text="État : Début",
            font=('Arial', 16, 'bold'),
            bg='#2c3e50',
            fg='#3498db'
        )
        self.state_label.pack(pady=15)
        
        # Frame pour les exigences
        req_frame = tk.Frame(self.root, bg='#34495e', relief='solid', bd=1)
        req_frame.pack(pady=10, padx=40, fill='both', expand=True)
        
        tk.Label(
            req_frame,
            text="Exigences du mot de passe :",
            font=('Arial', 12, 'bold'),
            bg='#34495e',
            fg='#ecf0f1'
        ).pack(anchor='w', padx=10, pady=10)
        
        self.requirements_text = tk.Text(
            req_frame,
            height=8,
            font=('Arial', 11),
            bg='#34495e',
            fg='#ecf0f1',
            relief='flat',
            state='disabled'
        )
        self.requirements_text.pack(padx=10, pady=5, fill='both', expand=True)
        
        # Message de résultat
        self.result_label = tk.Label(
            self.root,
            text="",
            font=('Arial', 14, 'bold'),
            bg='#2c3e50'
        )
        self.result_label.pack(pady=15)
        
        # Initialiser l'affichage
        self.update_display()
    
    def toggle_password(self):
        """Afficher/cacher le mot de passe"""
        if self.show_password.get():
            self.password_entry.config(show='')
        else:
            self.password_entry.config(show='•')
    
    def on_password_change(self, *args):
        """Appelé quand le mot de passe change"""
        password = self.password_var.get()
        self.automaton.process(password)
        self.update_display()
    
    def update_display(self):
        """Mettre à jour l'affichage"""
        state = self.automaton.current_state
        checks = self.automaton.checks
        
        # Mettre à jour l'état
        self.state_label.config(text=f"État : {state.value}")
        
        # Mettre à jour les exigences
        self.requirements_text.config(state='normal')
        self.requirements_text.delete('1.0', 'end')
        
        requirements = [
            ("✓" if checks['length'] else "✗", "Minimum 8 caractères", checks['length']),
            ("✓" if checks['upper'] else "✗", "Au moins 1 majuscule (A-Z)", checks['upper']),
            ("✓" if checks['digit'] else "✗", "Au moins 1 chiffre (0-9)", checks['digit']),
            ("✓" if checks['special'] else "✗", "Au moins 1 caractère spécial (!@#$...)", checks['special']),
            ("✓" if checks['no_space'] else "✗", "Pas d'espaces", checks['no_space'])
        ]
        
        for symbol, text, check in requirements:
            color = '#2ecc71' if check else '#e74c3c'
            self.requirements_text.insert('end', f"{symbol} {text}\n")
            line_start = self.requirements_text.index(f"end-2c linestart")
            line_end = self.requirements_text.index(f"end-2c lineend")
            self.requirements_text.tag_add(f"tag_{text}", line_start, line_end)
            self.requirements_text.tag_config(f"tag_{text}", foreground=color)
        
        self.requirements_text.config(state='disabled')
        
        # Mettre à jour le résultat
        if state == State.VALID:
            self.result_label.config(
                text="✓ Mot de passe valide !",
                fg='#2ecc71'
            )
            self.state_label.config(fg='#2ecc71')
        elif state == State.INVALID:
            self.result_label.config(
                text="✗ Mot de passe invalide",
                fg='#e74c3c'
            )
            self.state_label.config(fg='#e74c3c')
        else:
            self.result_label.config(text="")
            self.state_label.config(fg='#3498db')

def main():
    root = tk.Tk()
    app = PasswordValidatorGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()