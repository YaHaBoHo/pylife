import pyglet

window = pyglet.window.Window()

# TODO : Batch vs Group
batch = pyglet.graphics.Batch()


creature_sheet = pyglet.image.load(filename="resources/images/creature_25.png")
creature_grid = pyglet.image.ImageGrid(creature_sheet, rows=1, columns=3)


a = pyglet.sprite.Sprite(img=creature_grid[0], x=700, y=150, z=100, batch=batch)
b = pyglet.sprite.Sprite(img=creature_grid[1], x=500, y=350, z=100, batch=batch)


@window.event
def on_draw():
    window.clear()
    batch.draw()


def update(dt: float):
    a.x -= 10 * dt


pyglet.clock.schedule_interval(update, 1 / 60)

pyglet.app.run()
