import customtkinter as ctk
from tkinter import filedialog, messagebox
import cv2
import os
from PIL import Image, ImageTk
import threading
import time

# Configuración de apariencia
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class VideoFrameExtractor(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Extractor de Fotogramas")
        self.geometry("900x700")
        self.minsize(800, 600)
        
        # Variables
        self.video_path = ""
        self.cap = None
        self.is_playing = False
        self.current_frame = 0
        self.total_frames = 0
        self.fps = 0
        
        self.create_widgets()
        
    def create_widgets(self):
        # Frame principal
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Frame superior - Selección de video
        top_frame = ctk.CTkFrame(main_frame)
        top_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(top_frame, text="Seleccionar Video:", font=("Arial", 14, "bold")).pack(anchor="w")
        
        video_select_frame = ctk.CTkFrame(top_frame)
        video_select_frame.pack(fill="x", pady=5)
        
        self.video_label = ctk.CTkLabel(video_select_frame, text="Ningún video seleccionado", 
                                       text_color="gray")
        self.video_label.pack(side="left", padx=5)
        
        ctk.CTkButton(video_select_frame, text="Buscar Video", 
                     command=self.select_video, width=120).pack(side="right", padx=5)
        
        # Frame de previsualización
        preview_frame = ctk.CTkFrame(main_frame)
        preview_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(preview_frame, text="Vista Previa:", font=("Arial", 14, "bold")).pack(anchor="w")
        
        self.preview_label = ctk.CTkLabel(preview_frame, text="Selecciona un video para previsualizar",
                                         text_color="gray", justify="center")
        self.preview_label.pack(expand=True, fill="both", padx=10, pady=10)
        
        # Controles de reproducción
        controls_frame = ctk.CTkFrame(main_frame)
        controls_frame.pack(fill="x", padx=10, pady=5)
        
        self.play_btn = ctk.CTkButton(controls_frame, text="▶ Reproducir", 
                                     command=self.toggle_play, width=100, state="disabled")
        self.play_btn.pack(side="left", padx=5)
        
        self.frame_slider = ctk.CTkSlider(controls_frame, from_=0, to=100, state="disabled",
                                         command=self.on_slider_change)
        self.frame_slider.pack(side="left", fill="x", expand=True, padx=5)
        
        self.time_label = ctk.CTkLabel(controls_frame, text="00:00 / 00:00")
        self.time_label.pack(side="right", padx=5)
        
        # Configuración de extracción
        config_frame = ctk.CTkFrame(main_frame)
        config_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(config_frame, text="Configuración de Extracción:", 
                    font=("Arial", 14, "bold")).pack(anchor="w")
        
        # Intervalo
        interval_frame = ctk.CTkFrame(config_frame)
        interval_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(interval_frame, text="Intervalo (segundos):").pack(side="left")
        self.interval_var = ctk.StringVar(value="1.0")
        self.interval_entry = ctk.CTkEntry(interval_frame, textvariable=self.interval_var, width=80)
        self.interval_entry.pack(side="left", padx=5)
        
        # Formato
        format_frame = ctk.CTkFrame(config_frame)
        format_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(format_frame, text="Formato:").pack(side="left")
        self.format_var = ctk.StringVar(value="jpg")
        format_combo = ctk.CTkComboBox(format_frame, values=["jpg", "png", "bmp"], 
                                      variable=self.format_var, width=80)
        format_combo.pack(side="left", padx=5)
        
        # Calidad
        quality_frame = ctk.CTkFrame(config_frame)
        quality_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(quality_frame, text="Calidad JPEG:").pack(side="left")
        self.quality_slider = ctk.CTkSlider(quality_frame, from_=1, to=100, number_of_steps=99)
        self.quality_slider.set(95)
        self.quality_slider.pack(side="left", fill="x", expand=True, padx=5)
        self.quality_label = ctk.CTkLabel(quality_frame, text="95")
        self.quality_label.pack(side="right", padx=5)
        
        # Botón de extracción
        extract_frame = ctk.CTkFrame(main_frame)
        extract_frame.pack(fill="x", padx=10, pady=10)
        
        self.extract_btn = ctk.CTkButton(extract_frame, text="🎬 Extraer Fotogramas", 
                                        command=self.start_extraction, 
                                        state="disabled", height=40, font=("Arial", 14, "bold"))
        self.extract_btn.pack(fill="x")
        
        # Progress bar
        self.progress_bar = ctk.CTkProgressBar(main_frame)
        self.progress_bar.pack(fill="x", padx=10, pady=5)
        self.progress_bar.set(0)
        
        self.status_label = ctk.CTkLabel(main_frame, text="Listo", text_color="gray")
        self.status_label.pack(pady=5)
        
        # Bind events
        self.quality_slider.configure(command=self.update_quality_label)
        
    def update_quality_label(self, value):
        self.quality_label.configure(text=str(int(float(value))))
        
    def select_video(self):
        file_path = filedialog.askopenfilename(
            filetypes=[
                ("Videos", "*.mp4 *.avi *.mov *.mkv *.wmv *.flv"),
                ("Todos los archivos", "*.*")
            ]
        )
        
        if file_path:
            self.video_path = file_path
            self.video_label.configure(text=os.path.basename(file_path))
            self.load_video()
            
    def load_video(self):
        try:
            if self.cap:
                self.cap.release()
                
            self.cap = cv2.VideoCapture(self.video_path)
            
            if not self.cap.isOpened():
                messagebox.showerror("Error", "No se pudo abrir el video")
                return
            
            self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
            self.fps = self.cap.get(cv2.CAP_PROP_FPS)
            duration = self.total_frames / self.fps
            
            # Habilitar controles
            self.play_btn.configure(state="normal")
            self.frame_slider.configure(state="normal", to=self.total_frames)
            self.extract_btn.configure(state="normal")
            
            # Mostrar información
            mins, secs = divmod(duration, 60)
            time_str = f"{int(mins):02d}:{int(secs):02d}"
            self.time_label.configure(text=f"00:00 / {time_str}")
            
            # Mostrar primer frame
            self.show_frame(0)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar el video: {str(e)}")
            
    def show_frame(self, frame_num):
        if self.cap is None:
            return
            
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
        ret, frame = self.cap.read()
        
        if ret:
            # Convertir BGR to RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Redimensionar para previsualización
            height, width = frame_rgb.shape[:2]
            max_size = 400
            if width > max_size or height > max_size:
                scale = max_size / max(width, height)
                new_width = int(width * scale)
                new_height = int(height * scale)
                frame_rgb = cv2.resize(frame_rgb, (new_width, new_height))
            
            # Convertir a ImageTk
            pil_image = Image.fromarray(frame_rgb)
            ctk_image = ctk.CTkImage(light_image=pil_image, dark_image=pil_image, 
                                   size=(pil_image.width, pil_image.height))
            
            self.preview_label.configure(image=ctk_image, text="")
            
            # Actualizar tiempo
            current_time = frame_num / self.fps
            total_time = self.total_frames / self.fps
            mins, secs = divmod(current_time, 60)
            total_mins, total_secs = divmod(total_time, 60)
            
            self.time_label.configure(
                text=f"{int(mins):02d}:{int(secs):02d} / {int(total_mins):02d}:{int(total_secs):02d}"
            )
            
            self.current_frame = frame_num
            self.frame_slider.set(frame_num)
            
    def on_slider_change(self, value):
        frame_num = int(float(value))
        if frame_num != self.current_frame:
            self.show_frame(frame_num)
            
    def toggle_play(self):
        if not self.cap:
            return
            
        self.is_playing = not self.is_playing
        
        if self.is_playing:
            self.play_btn.configure(text="⏸ Pausar")
            self.play_video()
        else:
            self.play_btn.configure(text="▶ Reproducir")
            
    def play_video(self):
        def update():
            while self.is_playing and self.current_frame < self.total_frames - 1:
                self.current_frame += 1
                self.show_frame(self.current_frame)
                time.sleep(1 / self.fps)
                
            self.is_playing = False
            self.play_btn.configure(text="▶ Reproducir")
            
        thread = threading.Thread(target=update, daemon=True)
        thread.start()
        
    def start_extraction(self):
        try:
            intervalo = float(self.interval_var.get())
            if intervalo <= 0:
                messagebox.showerror("Error", "El intervalo debe ser mayor a 0")
                return
                
            output_folder = filedialog.askdirectory(title="Seleccionar carpeta de destino")
            if not output_folder:
                return
                
            # Deshabilitar botones durante la extracción
            self.extract_btn.configure(state="disabled")
            self.play_btn.configure(state="disabled")
            self.status_label.configure(text="Extrayendo fotogramas...", text_color="yellow")
            
            # Ejecutar en hilo separado
            thread = threading.Thread(
                target=self.extract_frames,
                args=(output_folder, intervalo),
                daemon=True
            )
            thread.start()
            
        except ValueError:
            messagebox.showerror("Error", "Intervalo debe ser un número válido")
        except Exception as e:
            messagebox.showerror("Error", f"Error: {str(e)}")
            
    def extract_frames(self, output_folder, intervalo):
        try:
            if not os.path.exists(output_folder):
                os.makedirs(output_folder)
                
            cap = cv2.VideoCapture(self.video_path)
            intervalo_frames = int(self.fps * intervalo)
            
            total_to_extract = (self.total_frames // intervalo_frames) + 1
            extracted = 0
            
            for frame_num in range(0, self.total_frames, intervalo_frames):
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
                ret, frame = cap.read()
                
                if ret:
                    # Crear nombre con timestamp
                    tiempo_actual = frame_num / self.fps
                    horas = int(tiempo_actual // 3600)
                    minutos = int((tiempo_actual % 3600) // 60)
                    segundos = tiempo_actual % 60
                    
                    nombre_archivo = f"frame_{horas:02d}-{minutos:02d}-{segundos:06.3f}.{self.format_var.get()}"
                    ruta_completa = os.path.join(output_folder, nombre_archivo)
                    
                    # Guardar imagen
                    if self.format_var.get().lower() in ['jpg', 'jpeg']:
                        cv2.imwrite(ruta_completa, frame, 
                                   [cv2.IMWRITE_JPEG_QUALITY, int(self.quality_slider.get())])
                    else:
                        cv2.imwrite(ruta_completa, frame)
                    
                    extracted += 1
                    progress = extracted / total_to_extract
                    
                    # Actualizar UI desde el hilo principal
                    self.after(0, lambda p=progress: self.progress_bar.set(p))
                    self.after(0, lambda e=extracted, t=total_to_extract: 
                              self.status_label.configure(
                                  text=f"Extrayendo... {e}/{t} fotogramas",
                                  text_color="yellow"
                              ))
            
            cap.release()
            
            # Finalizar
            self.after(0, self.extraction_complete, extracted, output_folder)
            
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Error", f"Error durante extracción: {str(e)}"))
            self.after(0, self.reset_ui)
            
    def extraction_complete(self, extracted, output_folder):
        self.progress_bar.set(1.0)
        self.status_label.configure(
            text=f"✅ Extracción completada! {extracted} fotogramas guardados",
            text_color="green"
        )
        self.reset_ui()
        
        messagebox.showinfo("Completado", 
                          f"Se extrajeron {extracted} fotogramas\nGuardados en: {output_folder}")
        
    def reset_ui(self):
        self.extract_btn.configure(state="normal")
        self.play_btn.configure(state="normal")
        
    def on_closing(self):
        if self.cap:
            self.cap.release()
        self.destroy()

if __name__ == "__main__":
    app = VideoFrameExtractor()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()