import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk, ImageDraw, ImageFilter
import requests
from io import BytesIO
import pandas as pd
import matplotlib.pyplot as plt
import networkx as nx
import random
import os

API_KEY = os.environ.get('TMDB_API_KEY')
if not API_KEY:
    raise SystemExit('Falta la variable de entorno TMDB_API_KEY (tu API key de TMDB).')
BASE_URL = 'https://api.themoviedb.org/3'

def obtener_generos():
    url = f'{BASE_URL}/genre/movie/list?api_key={API_KEY}&language=es-ES'
    response = requests.get(url)
    data = response.json()
    return {genre['id']: genre['name'] for genre in data['genres']}

def obtener_peliculas_populares(num_peliculas=15): 
    peliculas = []
    while len(peliculas) < num_peliculas:
        pagina_aleatoria = random.randint(1, 20)
        url = f'{BASE_URL}/movie/popular?api_key={API_KEY}&language=es-ES&page={pagina_aleatoria}'
        response = requests.get(url)
        if response.status_code != 200:
            break
        data = response.json()['results']
        peliculas.extend(data)
    return peliculas[:num_peliculas]


def obtener_peliculas_por_genero(genero_id, cantidad=3):
    url = f'{BASE_URL}/discover/movie?api_key={API_KEY}&language=es-ES&with_genres={genero_id}&sort_by=popularity.desc'
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()['results'][:cantidad]
    return []

def estilizar_poster(pil_img): 
    radius = 20
    mask = Image.new('L', pil_img.size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle([0, 0, pil_img.size[0], pil_img.size[1]], radius=radius, fill=255)

    rounded = pil_img.copy()
    rounded.putalpha(mask)

    shadow = Image.new('RGBA', (pil_img.size[0] + 10, pil_img.size[1] + 10), (0, 0, 0, 0))
    shadow_draw = ImageDraw.Draw(shadow)
    shadow_draw.rounded_rectangle([5, 5, pil_img.size[0] + 5, pil_img.size[1] + 5],
                                  radius=radius, fill=(0, 0, 0, 180))
    shadow = shadow.filter(ImageFilter.GaussianBlur(5))

    combined = Image.new('RGBA', shadow.size, (0, 0, 0, 0))
    combined.paste(shadow, (0, 0))
    combined.paste(rounded, (5, 5), mask=rounded)

    return combined.convert("RGB")

class App:
    
    def __init__(self, root, peliculas, generos_dict):
        self.root = root
        self.peliculas = peliculas
        self.generos_dict = generos_dict
        self.indice = 0
        self.matriz = pd.DataFrame([0]*len(generos_dict), index=generos_dict.values(), columns=['Usuario'])

        self.root.title("🎬 Swipe&Watch - Tu Netflix Casero")
        self.root.configure(bg="#141414")
        self.root.geometry("800x900")

        self.lbl_img = tk.Label(root, bg="#141414")
        self.lbl_img.pack(pady=10)

        self.lbl_titulo = tk.Label(root, font=('Helvetica', 20, 'bold'),
                                   wraplength=700, fg="white", bg="#141414")
        self.lbl_titulo.pack(pady=5)

        self.lbl_generos = tk.Label(root, font=('Helvetica', 13, 'bold'),
                                    fg="#e50914", bg="#141414")
        self.lbl_generos.pack()

        # Dentro del __init__ de App
        frame_resumen = tk.Frame(root, bg="#141414", bd=0, highlightthickness=0)
        frame_resumen.pack(pady=10)

        self.txt_resumen = tk.Text(
            frame_resumen,
            wrap=tk.WORD,
            height=8,
            width=80,
            font=('Helvetica', 12),
            fg="white",
            bg="#141414",
            relief="flat",
            borderwidth=0,
            insertbackground="white",
            highlightthickness=0
        )
        self.txt_resumen.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Scrollbar oscura
        self.scrollbar = tk.Scrollbar(
            frame_resumen,
            command=self.txt_resumen.yview,
            bg="#141414",
            troughcolor="#141414",
            activebackground="#e50914",
        )
        self.txt_resumen.config(yscrollcommand=lambda first, last: self.scroll_callback(first, last))

        frame_botones = tk.Frame(root, bg="#141414")
        frame_botones.pack(pady=25)

        self.swipe_canvas = tk.Canvas(frame_botones, width=400, height=50,
                                      bg="#262626", highlightthickness=0)
        self.swipe_canvas.grid(row=0, column=0, padx=10)
        
        self.swipe_canvas.create_text(200, 25, text="⬅️ No me gusta     |      Me gusta ➡️",
                                      tags="label", fill="white", font=('Helvetica', 11, 'bold'))

        self.swipe_rect = self.swipe_canvas.create_rectangle(200, 0, 220, 50,
                                                     fill="#e50914", tags="slider", outline="")


        self.swipe_canvas.tag_bind("slider", "<ButtonPress-1>", self.iniciar_swipe)
        self.swipe_canvas.tag_bind("slider", "<B1-Motion>", self.arrastrar_swipe)
        self.swipe_canvas.tag_bind("slider", "<ButtonRelease-1>", self.soltar_swipe)

        self.mostrar_pelicula()

     
    def scroll_callback(self, first, last):
        self.txt_resumen.yview_moveto(first)

        # Muestra u oculta la scrollbar si hay contenido desbordado
        if float(last) < 1.0:
            self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        else:
            self.scrollbar.pack_forget()

    def mostrar_pelicula(self):
        if self.indice >= len(self.peliculas):
            self.mostrar_recomendaciones()
            return

        peli = self.peliculas[self.indice]
        titulo = peli.get('title', 'Sin título')
        resumen = peli.get('overview', 'Sin resumen disponible')
        poster_path = peli.get('poster_path')
        poster_url = f"https://image.tmdb.org/t/p/w342{poster_path}" if poster_path else None
        generos = [self.generos_dict.get(gid, '') for gid in peli.get('genre_ids', [])]

        self.lbl_titulo.config(text=titulo)
        self.lbl_generos.config(text="Géneros: " + ", ".join(generos))
        self.txt_resumen.delete(1.0, tk.END)
        self.txt_resumen.insert(tk.END, resumen)

        if poster_url:
            try:
                img_data = requests.get(poster_url).content
                pil_img = Image.open(BytesIO(img_data)).resize((320, 480))
                estilizado = estilizar_poster(pil_img)
                self.tk_img = ImageTk.PhotoImage(estilizado)
                self.lbl_img.config(image=self.tk_img)
            except:
                self.lbl_img.config(image='')
        else:
            self.lbl_img.config(image='')

    def me_gusta(self):
        peli = self.peliculas[self.indice]
        for gid in peli.get('genre_ids', []):
            nombre = self.generos_dict.get(gid)
            if nombre:
                self.matriz.loc[nombre, 'Usuario'] += 1
        self.indice += 1
        self.mostrar_pelicula()
        self.swipe_canvas.coords(self.swipe_rect, 200, 0, 220, 50)
    def no_gusta(self):
        self.indice += 1
        self.mostrar_pelicula()
        self.swipe_canvas.coords(self.swipe_rect, 200, 0, 220, 50)

    def iniciar_swipe(self, event):
        self.swipe_start_x = event.x

    def arrastrar_swipe(self, event):
        dx = event.x - self.swipe_start_x
        x1, y1, x2, y2 = self.swipe_canvas.coords(self.swipe_rect)
        new_x1 = max(0, min(360, x1 + dx))
        new_x2 = new_x1 + 40
        self.swipe_canvas.coords(self.swipe_rect, new_x1, y1, new_x2, y2)
        self.swipe_start_x = event.x

    def soltar_swipe(self, event):
        x1, _, x2, _ = self.swipe_canvas.coords(self.swipe_rect)
        if x2 >= 390:
            self.me_gusta()
        elif x1 <= 10:
            self.no_gusta()
        else:
            self.swipe_canvas.coords(self.swipe_rect, 180, 0, 220, 50)

    def mostrar_recomendaciones(self):
        preferencias = self.matriz['Usuario'].sort_values(ascending=False)
        top_generos = preferencias[preferencias > 0].index.tolist()

        if len(top_generos) < 2:
            messagebox.showinfo("Sin suficientes datos", "No hay suficientes películas marcadas como favoritas.")
            self.root.quit()
            return

        genero_1 = [k for k, v in self.generos_dict.items() if v == top_generos[0]][0]
        genero_2 = [k for k, v in self.generos_dict.items() if v == top_generos[1]][0]

        pelis_recomendadas = obtener_peliculas_por_genero(genero_1, 3) + obtener_peliculas_por_genero(genero_2, 2)

        texto = "🍿 Recomendaciones según tus gustos:\n\n"
        for i, peli in enumerate(pelis_recomendadas, 1):
            generos_reco = [self.generos_dict.get(gid, '') for gid in peli['genre_ids']]
            anio = peli.get('release_date', '????')[:4]
            texto += f"{i}. {peli['title']} ({anio})\n   🎭 {', '.join(generos_reco)}\n"

        self.mostrar_matriz()
        self.mostrar_grafo()
        self.mostrar_popup_final(texto)

    def mostrar_popup_final(self, mensaje):
        ventana = tk.Toplevel(self.root)
        ventana.title("🎉 Recomendaciones Finales")
        ventana.configure(bg="#141414")
        ventana.geometry("600x400")
        tk.Label(ventana, text="✨ Tus Recomendaciones", font=('Helvetica', 16, 'bold'),
                 fg="white", bg="#141414").pack(pady=10)
        tk.Message(ventana, text=mensaje, width=550, font=('Helvetica', 12),
                   fg="white", bg="#141414").pack(padx=20, pady=10)
        tk.Button(ventana, text="Salir", command=self.root.quit,
                  bg="#e50914", fg="white", font=('Helvetica', 12, 'bold')).pack(pady=20)

    def mostrar_matriz(self):
        ventana = tk.Toplevel(self.root)
        ventana.title("📊 Matriz de Preferencias")
        ventana.configure(bg="#141414")
        ventana.geometry("400x500")
        sorted_matrix = self.matriz.sort_values(by='Usuario', ascending=False)
        tk.Label(ventana, text="🎭 Género", font=('Helvetica', 12, 'bold'),
                 fg="white", bg="#141414").grid(row=0, column=0, padx=10, pady=5)
        tk.Label(ventana, text="❤️ Preferencia", font=('Helvetica', 12, 'bold'),
                 fg="white", bg="#141414").grid(row=0, column=1, padx=10, pady=5)
        for i, (genero, row) in enumerate(sorted_matrix.iterrows(), start=1):
            tk.Label(ventana, text=genero, font=('Helvetica', 11),
                     fg="white", bg="#141414").grid(row=i, column=0, padx=10, sticky='w')
            tk.Label(ventana, text=str(row['Usuario']), font=('Helvetica', 11),
                     fg="white", bg="#141414").grid(row=i, column=1, padx=10)

    def mostrar_grafo(self):
        G = nx.DiGraph()
        G.add_node("Usuario", color="#e50914")
        for genero, peso in self.matriz['Usuario'].items():
            if peso > 0:
                G.add_node(genero, color="#1DB954")
                G.add_edge("Usuario", genero, weight=peso)
        pos = nx.spring_layout(G, seed=42)
        colors = [nx.get_node_attributes(G, 'color')[n] for n in G.nodes]
        weights = [G[u][v]['weight'] for u, v in G.edges]
        plt.figure(figsize=(10, 6))
        nx.draw(G, pos, with_labels=True, node_color=colors, edge_color='gray',
                width=weights, font_size=10, node_size=1500)
        nx.draw_networkx_edge_labels(G, pos,
                edge_labels={(u, v): G[u][v]['weight'] for u, v in G.edges})
        plt.title("🔗 Grafo de Preferencias del Usuario", fontsize=14)
        plt.show()



def main():
    generos = obtener_generos()
    peliculas = obtener_peliculas_populares(14)
    root = tk.Tk()
    app = App(root, peliculas, generos)
    root.mainloop()

if __name__ == "__main__":
    main()
