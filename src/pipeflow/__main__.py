from gui.app import Application
import os

if __name__ == "__main__":
    scaling = float(os.environ["SCALING"]) if "SCALING" in os.environ else 1

    app = Application(scaling=scaling)
    app.mainloop()
