import sqlite3
import random
import tkinter as tk
from tkinter import messagebox

# --- 1. Base de Datos (SQLite3) - Tu Código Original ---
DB_NAME = 'math_game.db'

def setup_db():
    """Crea la tabla de puntuaciones si no existe."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # Tabla de Usuarios/Puntuaciones
    c.execute('''
        CREATE TABLE IF NOT EXISTS scores (
            id INTEGER PRIMARY KEY,
            username TEXT NOT NULL UNIQUE,
            score INTEGER DEFAULT 0
        )
    ''')
    conn.commit()
    conn.close()

def get_score(username):
    """Obtiene la puntuación actual de un usuario."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('SELECT score FROM scores WHERE username = ?', (username,))
    result = c.fetchone()
    conn.close()
    return result[0] if result else 0

def update_score(username, points):
    """Actualiza la puntuación del usuario. Inserta si no existe."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # Intenta actualizar el puntaje si el usuario ya existe
    c.execute('UPDATE scores SET score = score + ? WHERE username = ?', (points, username))
    if c.rowcount == 0:
        # Si no existe, inserta un nuevo registro
        c.execute('INSERT INTO scores (username, score) VALUES (?, ?)', (username, points))
    conn.commit()
    conn.close()
# --------------------------------------------------------


# --- 2. Lógica del Juego (Python) ---
class MathGame:
    def __init__(self, username):
        self.username = username
        self.current_score = get_score(username)
        self.operation = None 
        self.question = {}

    def set_operation(self, op):
        """Establece la operación matemática para el juego."""
        self.operation = op

    def generate_question(self):
        """Genera una nueva pregunta basada en la operación actual."""
        # Números base (ajustados para primaria básica)
        num1 = random.randint(1, 15)
        num2 = random.randint(1, 10)
        correct_answer = 0
        
        if self.operation == 'suma':
            question_text = f"{num1} + {num2}"
            correct_answer = num1 + num2
        elif self.operation == 'resta':
            # Asegurar que el resultado no sea negativo
            if num1 < num2:
                num1, num2 = num2, num1
            question_text = f"{num1} - {num2}"
            correct_answer = num1 - num2
        elif self.operation == 'multiplicacion':
            # Limitar factores para facilitar el aprendizaje
            num1 = random.randint(1, 10)
            num2 = random.randint(1, 10)
            question_text = f"{num1} x {num2}"
            correct_answer = num1 * num2
        elif self.operation == 'division':
            # Asegurar que la división sea exacta
            divisor = random.randint(1, 5)
            correct_answer = random.randint(1, 10)
            num1 = correct_answer * divisor
            num2 = divisor
            question_text = f"{num1} / {num2}"
        else:
            return None

        # Generar 3 opciones: 1 correcta y 2 incorrectas
        options = [correct_answer]
        while len(options) < 3:
            # Generar una respuesta falsa cerca de la correcta
            # Usar un rango de desviación basado en la magnitud de la respuesta
            deviation = random.choice([-3, -2, -1, 1, 2, 3])
            fake_answer = correct_answer + deviation
            # Asegurarse de que sea positivo y único
            if fake_answer > 0 and fake_answer not in options:
                options.append(fake_answer)

        random.shuffle(options)

        self.question = {
            'text': question_text,
            'correct': correct_answer,
            'options': options
        }
        return self.question

    def check_answer(self, user_answer):
        """Evalúa la respuesta del usuario y actualiza la puntuación."""
        is_correct = user_answer == self.question['correct']
        
        if is_correct:
            points = 20
            self.current_score += points
            result_message = f"¡Correcto! Ganaste {points} puntos."
        else:
            points = -40 # El doble de 20
            self.current_score += points
            result_message = f"¡Incorrecto! Perdiste {abs(points)} puntos.\nLa respuesta correcta era {self.question['correct']}."
            
        # Actualizar la base de datos (con el puntaje acumulado o restado)
        update_score(self.username, points)
        
        return is_correct, result_message

    def get_current_score(self):
        """Devuelve la puntuación actual del juego."""
        return self.current_score
# --------------------------------------------------------


# --- 3. Interfaz Gráfica (Tkinter) ---

class MathGameApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Math Game para Primaria")
        self.geometry("600x400")
        
        setup_db() # Configurar la base de datos al inicio
        self.game = None
        self.username = None

        self._frame = None
        self.switch_frame(LoginFrame)

    def switch_frame(self, frame_class):
        """Cambia el frame (pantalla) principal de la aplicación."""
        new_frame = frame_class(self)
        if self._frame is not None:
            self._frame.destroy()
        self._frame = new_frame
        self._frame.pack(fill="both", expand=True)

    def start_game(self, username, operation):
        """Inicializa la lógica del juego y cambia a la pantalla de juego."""
        self.username = username
        self.game = MathGame(username) # Inicializa el juego
        self.game.set_operation(operation)
        self.switch_frame(GameFrame)

# --- Frames (Vistas) de la Aplicación ---

class LoginFrame(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        
        # Estilo
        tk.Label(self, text="Bienvenido al Juego de Matemáticas", font=("Arial", 18, "bold")).pack(pady=30)
        
        tk.Label(self, text="Ingresa tu Nombre:", font=("Arial", 12)).pack(pady=5)
        self.username_entry = tk.Entry(self, font=("Arial", 14), width=20)
        self.username_entry.pack(pady=5)
        
        tk.Button(self, 
                  text="Comenzar a Jugar", 
                  command=self.login, 
                  font=("Arial", 12),
                  bg="#4CAF50", fg="white", activebackground="#6ABB6C").pack(pady=20)

    def login(self):
        username = self.username_entry.get().strip()
        if username:
            self.master.username = username
            self.master.switch_frame(OperationSelectFrame)
        else:
            messagebox.showerror("Error", "Por favor, ingresa tu nombre.")

class OperationSelectFrame(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        
        tk.Label(self, text=f"Hola, {master.username}. Elige una Operación:", font=("Arial", 16, "bold")).pack(pady=20)
        
        operations = {
            "➕ Suma" : "suma",
            "➖ Resta" : "resta",
            "✖️ Multiplicación" : "multiplicacion",
            "➗ División" : "division"
        }
        
        for text, op_key in operations.items():
            tk.Button(self, 
                      text=text, 
                      command=lambda k=op_key: master.start_game(master.username, k), 
                      font=("Arial", 14),
                      width=20,
                      bg="#2196F3", fg="white", activebackground="#4DAAEA").pack(pady=10)

class GameFrame(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.game = master.game
        
        # Etiqueta de Puntuación
        self.score_label = tk.Label(self, text="", font=("Arial", 12), fg="#FF5722")
        self.score_label.pack(pady=(10, 5))

        # Etiqueta de Pregunta
        self.question_label = tk.Label(self, text="Cargando Pregunta...", font=("Arial", 28, "bold"), pady=10)
        self.question_label.pack(pady=30)
        
        # Contenedor para botones de respuesta
        self.options_frame = tk.Frame(self)
        self.options_frame.pack(pady=10)
        
        self.answer_buttons = []
        for i in range(3):
            # Usar un lambda para pasar el índice del botón a la función check_answer
            btn = tk.Button(self.options_frame, 
                            text=f"Opción {i+1}", 
                            font=("Arial", 16), 
                            width=10, 
                            height=2,
                            command=lambda i=i: self.check_answer(i),
                            bg="#9CCC65", activebackground="#AED581")
            btn.pack(side="left", padx=15)
            self.answer_buttons.append(btn)
            
        # Botón para salir/cambiar operación
        tk.Button(self, text="🔙 Cambiar Operación", command=lambda: master.switch_frame(OperationSelectFrame)).pack(pady=20)

        self.update_score_display()
        self.load_new_question()

    def update_score_display(self):
        """Actualiza el texto de la puntuación en pantalla."""
        score = self.game.get_current_score()
        self.score_label.config(text=f"👤 Usuario: {self.master.username} | 🌟 Puntuación: {score} pts")

    def load_new_question(self):
        """Genera y muestra una nueva pregunta en la interfaz."""
        question_data = self.game.generate_question()
        
        if question_data:
            self.question_label.config(text=f"¿Cuánto es {question_data['text']}?")
            for i, option in enumerate(question_data['options']):
                self.answer_buttons[i].config(text=str(option), state=tk.NORMAL)
        else:
            self.question_label.config(text="Error. Selecciona una operación.")

    def check_answer(self, option_index):
        """Maneja la lógica al hacer clic en un botón de respuesta."""
        try:
            # Obtener la respuesta del texto del botón
            user_answer = int(self.answer_buttons[option_index]['text'])
        except ValueError:
            return # Evitar errores si el texto no es un número

        is_correct, result_message = self.game.check_answer(user_answer)
        
        # Mostrar el resultado
        messagebox.showinfo("Resultado", result_message)
        
        self.update_score_display()
        self.load_new_question()

# --- Punto de Ejecución Principal ---

if __name__ == "__main__":
    app = MathGameApp()
    app.mainloop()