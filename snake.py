import random
import tkinter as tk

N, CELL = 22, 22
SIZE = N * CELL
BG, GREEN = "#101921", "#a9f871"
KEYS = dict(left=(-1, 0), right=(1, 0), up=(0, -1), down=(0, 1))
KEYS.update(a=KEYS["left"], d=KEYS["right"], w=KEYS["up"], s=KEYS["down"])


class Snake:
    def __init__(self, root):
        self.root = root
        root.title("Snake Game")
        root.resizable(False, False)
        self.canvas = tk.Canvas(root, width=SIZE + 40, height=SIZE + 124,
                                bg=BG, highlightthickness=0)
        self.canvas.pack()
        self.best = 0
        self.timer = None
        self.reset()
        root.bind("<KeyPress>", self.key)
        root.bind("<FocusOut>", lambda e: self.pause() if self.state == "play" else None)

    def reset(self):
        self.body = [(11, 11), (10, 11), (9, 11)]
        self.direction = (1, 0)
        self.turns = []
        self.state = "ready"
        self.spawn()
        self.draw()

    def spawn(self):
        occupied = set(self.body)
        free = [(x, y) for x in range(N) for y in range(N) if (x, y) not in occupied]
        self.food = random.choice(free) if free else None
        if not free:
            self.state = "won"

    def pause(self):
        if self.timer is not None:
            self.root.after_cancel(self.timer)
            self.timer = None
        self.state = "paused"
        self.draw()

    def key(self, event):
        k = event.keysym.lower()
        if k == "escape":
            self.root.destroy()
            return
        if k == "r":
            self.pause()
            self.reset()
            return
        if k == "space" and self.state == "play":
            self.pause()
            return
        if k in ("space", "return") and self.state != "play":
            if self.state in ("lost", "won"):
                self.reset()
            self.state = "play"
            self.tick()
        elif k in KEYS and self.state in ("ready", "play"):
            dx, dy = self.turns[-1] if self.turns else self.direction
            if KEYS[k] == (-dx, -dy):
                return
            if KEYS[k] != (dx, dy) and len(self.turns) < 2:
                self.turns.append(KEYS[k])
            if self.state == "ready":
                self.state = "play"
                self.tick()

    def tick(self):
        self.timer = None
        if self.turns:
            self.direction = self.turns.pop(0)
        dx, dy = self.direction
        x, y = self.body[0]
        head = (x + dx, y + dy)
        eating = head == self.food
        if any(v < 0 or v >= N for v in head) or head in self.body[:-1]:
            self.state = "lost"
        else:
            self.body.insert(0, head)
            if eating:
                self.best = max(self.best, len(self.body) - 3)
                self.spawn()
            else:
                self.body.pop()
        self.draw()
        if self.state == "play":
            self.timer = self.root.after(max(65, 155 - 4 * (len(self.body) - 3)), self.tick)

    def draw(self):
        c = self.canvas
        c.delete("all")

        def label(x, y, text, size, color="white", anchor="center"):
            c.create_text(x, y, text=text, fill=color, anchor=anchor,
                          font=("Segoe UI", size, "bold"))

        mid = SIZE // 2 + 20
        label(20, 34, "SNAKE", 23, GREEN, "w")
        label(SIZE + 20, 35, f"SCORE  {len(self.body)-3:02}     BEST  {self.best:02}", 12, "white", "e")
        for i in range(N):
            for j in range(N):
                x, y = 20 + i * CELL, 68 + j * CELL
                c.create_rectangle(x, y, x + CELL, y + CELL, outline="",
                                   fill=("#192b34", "#1c3039")[(i+j) % 2])
        if self.food:
            x, y = 31 + CELL*self.food[0], 79 + CELL*self.food[1]
            c.create_oval(x-9, y-8, x+9, y+10, fill="#ff626d", outline="")
            c.create_oval(x, y-11, x+7, y-6, fill=GREEN, outline="")
        for i, (a, b) in enumerate(self.body):
            x, y = 31 + CELL*a, 79 + CELL*b
            c.create_rectangle(x-10, y-10, x+10, y+10, outline="",
                               fill=GREEN if not i else "#45cf96")
            if not i:
                dx, dy = self.direction
                for side in (-5, 5):
                    u, v = x + dx*4 + dy*side, y + dy*4 + dx*side
                    c.create_oval(u-2, v-2, u+2, v+2, fill=BG, outline="")
        if self.state != "play":
            title, action = {"ready": ("Ready?", "start"), "paused": ("Paused", "resume"),
                             "lost": ("Game over", "play again"), "won": ("You won!", "play again")}[self.state]
            c.create_rectangle(mid-135, 155, mid+135, 249, fill=BG, outline=GREEN)
            label(mid, 185, title, 20, GREEN)
            label(mid, 222, "Press Space to " + action, 12)
        label(mid, SIZE + 95, "Arrows / WASD   Move      Space   Pause      R   Reset      Esc   Quit", 10, "#adc4d0")


if __name__ == "__main__":
    window = tk.Tk()
    game = Snake(window)
    window.mainloop()
