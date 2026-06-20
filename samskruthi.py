import tkinter as tk
from tkinter import ttk
import webbrowser
import urllib.parse

def open_google_maps():
    start_location = location_entry.get()
    if not start_location:
        return

    # Encode the location to make it URL-safe
    encoded_location = urllib.parse.quote_plus(start_location)

    # Google Maps search query
    url = f"https://www.google.com/maps/search/coffee+shops+near+{encoded_location}/"
    webbrowser.open(url)

# GUI setup
window = tk.Tk()
window.title("Find Coffee Shops From a Location")

ttk.Label(window, text="Enter your starting location:").pack(pady=5)
location_entry = ttk.Entry(window, width=50)
location_entry.pack(pady=5)

search_button = ttk.Button(window, text="Find Coffee Shops", command=open_google_maps)
search_button.pack(pady=10)

window.mainloop()