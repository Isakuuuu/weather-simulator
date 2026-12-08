# Live Weather Simulator

## Demo

Demo Video: https://youtu.be/JCYXHtmLGsE

## GitHub Repository

https://github.com/Isakuuuu/weather-simulator

## Description

For my final project, I created a live weather simulator using Python and Pygame that takes real-world weather data and uses it to generate an interactive animated environment. The program uses the Open-Meteo API to retrieve current weather conditions in McKinney, Texas, including temperature, rainfall, wind speed, wind direction, cloud coverage, and the time of day.

The original goal of this project was to explore how real-world data could be used to control procedural animations and environments. As development progressed, the user interface and overall user experience became a much larger part of the project than I originally anticipated.

I wanted to create something that felt like an actual application rather than a program that simply opens a window and displays an animation. I took inspiration from Apple's Liquid Glass design, modern game interfaces, and various UI/UX design resources to make the program feel more modern, interactive, and enjoyable to use.

I also wanted to explore how these programming concepts could be applied to game development, animation, VFX, and environmental simulations.

## Features

- **Live Weather:** Retrieves real-world weather data and automatically updates it every 5 minutes while in Live mode.
- **Manual Weather:** Allows the user to independently change rainfall, cloud coverage, and the time of day.
- **Rain Particle System:** Generates falling rain particles based on rainfall intensity.
- **Wind Effects:** Uses wind speed and direction to control the movement of rain and clouds.
- **Procedural Clouds:** Uses multiple layers of random noise to generate more natural-looking clouds without using image textures.
- **Atmospheric Effects:** Changes the sky colors and cloud lighting depending on weather conditions and the time of day.
- **Weather Information:** Displays temperature, wind speed, rainfall, cloud coverage, and the current weather mode.
- **Error Handling:** Allows the program to continue running if the API becomes unavailable or the internet connection is lost.
- **Display Settings:** Supports fullscreen, borderless, and windowed display modes.
- **Display Confirmation:** Automatically reverts display changes if they are not confirmed within 10 seconds.
- **Text Scaling:** Allows the user to change the text size throughout the interface.
- **Interactive UI:** Supports mouse interaction, keyboard menu navigation, hover highlights, and animated interface elements.

## Project Files

- `project.py` - Runs the main program and connects all the different systems together.
- `weather.py` - Retrieves weather data from the API, handles connection errors, and converts weather measurements into values the simulation can use.
- `particles.py` - Generates, updates, and renders the rain particles.
- `environment.py` - Generates the sky gradients, atmospheric colors, procedural noise, and clouds.
- `ui.py` - Handles the user interface, menus, weather information, and manual weather controls.
- `display.py` - Handles native display resolution, display modes, and the display confirmation system.
- `requirements.txt` - Contains the third-party libraries required to run the program.
- `proposal.md` - Contains the original project idea, goals, challenges, and milestones.

## Design Considerations

A large part of my development process was focused on making the program more usable. In development I wanted more usability and with the Rain Matrix project i rain into window issues so this led me to learn how to retrieve the monitor's native resolution, manage window sizes, and implement different display modes for that project and for this one I wanted to reuse and expand on that same functionality for this project.

A part of what was being able to control and close the program without having to rely on the taskbar or the default window controls. This led to the development of a dedicated settings menu, keyboard navigation, mouse interaction, and a display confirmation system similar to what is commonly found in video games.

For the visual design, I was heavily inspired by Apple's Liquid Glass UI. I wanted to use transparent panels, rounded corners, pill-shaped buttons, and subtle borders so that the interface would complement the environment rather than take attention away from it.

I also studied the settings menu in various different games as a reference for how settings could be organized and interacted with. Riot Games' educational video on UI design helped me alot to better understand visual hierarchy, shape language, typography, color, animation, iconography, and how information should flow between menus.

A lot of the design process involved going back and forth between implementing functionality, testing it, and improving how it looked and felt. I wanted the interface to feel consistent, responsive, and modern rather than just displaying a collection of basic buttons and rectangles.

I also separated the different systems into individual Python files to make the program easier to understand, maintain, and expand on. Caching was used for the sky gradients and procedural clouds to avoid generating them every frame and improve performance.

## Challenges and Learning

Although I originally expected learning how to use an API to be one of the biggest challenges, retrieving the weather data itself was relatively straightforward. The more challenging part was figuring out how to take that information and use it to control the different systems within the program.

For example, I had to figure out how to convert rainfall measurements into the number of rain particles, use wind speed and direction to control their movement, and use cloud coverage to influence both the atmosphere and the procedural cloud generation.

I also explored using random noise to generate clouds. The first implementation used overlapping geometric shapes, but the clouds looked out of place compared to the rest of the environment. I replaced this with multiple layers of noise, color interpolation, and transparency to create softer and more natural-looking clouds.

The biggest challenge, however, was developing the user interface and making all the different systems work together. Creating a button was one thing, but making that button interact with the program correctly, communicate its current state, and behave consistently with the rest of the interface was much more challenging.

A significant amount of time was spent researching UI/UX design, experimenting with different layouts, fixing display issues, improving navigation, and refining the overall experience. I learned that making a program functional and making a program feel good to use are two different problems.

Throughout this project, I gained experience with APIs, particle systems, procedural generation, color interpolation, caching, classes, event handling, exception handling, and user interface design.

## Future Improvements

Some features I would like to explore in the future include:

- Allowing users to select different locations and retrieve weather data from anywhere in the world.
- Adding more weather conditions such as snow, fog, and thunderstorms.
- Adding more manual controls for wind speed, wind direction, and temperature.
- Creating smoother transitions between different weather conditions.
- Improving the appearance, movement, and depth of the procedural clouds.
- Adding more advanced atmospheric lighting and environmental effects.
- Continuing to improve the UI and user experience.
- Exploring how these same systems could be implemented in a 3D environment or game engine.

## How to Run

1. Clone or download the repository.
2. Open the repository in VS Code.
3. Install the required libraries using `pip install -r requirements.txt`.
4. Run the program using `python src/project.py` from the root of the repository.

An internet connection is required to retrieve live weather data. However, the program can still run offline using fallback weather and manual weather controls.

## Libraries and Technical Resources

- [Python](https://www.python.org/)
- [Pygame Community Edition](https://pyga.me/)
- [Pygame CE Documentation](https://pyga.me/docs/)
- [Requests Documentation](https://requests.readthedocs.io/)
- [Open-Meteo Weather API](https://open-meteo.com/)
- [Open-Meteo API Documentation](https://open-meteo.com/en/docs)

## UI/UX Research and Design References

- **Apple's Liquid Glass UI** - Visual reference for transparent panels, rounded corners, pill-shaped buttons, and a modern interface.
- [Riot Games - So You Wanna Make Games?? Episode 9: User Interface Design](https://www.youtube.com/watch?v=sc3h5JXtIzw) - Educational resource for UI/UX design, visual hierarchy, shape language, typography, color, iconography, animation, and information flow.
- **The Art of Game UI - Good VS Boring** - YouTube video used to research effective game interface design.
- [Justinmind - Game UI: Design Principles, Best Practices, and Examples](https://www.justinmind.com/ui-design/game) - Research into game interface design and usability.
- [Game Settings by Rita - Dribbble](https://dribbble.com/shots/8398387-Game-Settings) - Visual reference for settings menu design.
- [Dribbble - Settings UI Design References](https://dribbble.com/search/settings-ui) - Research into different settings menu layouts and visual styles.
- I also used Google, Google Images, Figma, YouTube, technical documentation, etc. to research programming concepts and UI/UX design throughout the project.