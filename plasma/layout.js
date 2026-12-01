// Plasma desktop script: top bar + floating, window-dodging dock.
// install.sh prepends: var NORD_LAUNCHERS = [...]; var NORD_TOGGLE_URL = "file:///...";
// Run by hand:  qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript "$(cat prelude.js layout.js)"

// Start clean: drop every existing panel (install.sh backs up the old layout first).
panels().forEach(function (p) { p.remove(); });

// ---------- top bar ----------
var top = new Panel();
top.location = "top";
top.height = 34;
top.lengthMode = "fill";
top.hiding = "none";
top.floating = false; // ignored on Plasma versions without the property; install.sh also sets it

var kickoff = top.addWidget("org.kde.plasma.kickoff");
kickoff.currentConfigGroup = ["General"];
kickoff.writeConfig("icon", "nord-snowflake");
kickoff.writeConfig("favoritesDisplay", 0);   // grid
kickoff.writeConfig("applicationsDisplay", 1); // list
kickoff.writeConfig("compactMode", true);
kickoff.writeConfig("switchCategoryOnHover", true);

top.addWidget("org.kde.plasma.appmenu");      // global menu for the focused app
top.addWidget("org.kde.plasma.panelspacer");

var clock = top.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("showDate", true);
clock.writeConfig("dateDisplayFormat", "BesideTime");
clock.writeConfig("dateFormat", "custom");
clock.writeConfig("customDateFormat", "ddd d MMM");
clock.writeConfig("autoFontAndSize", true);

top.addWidget("org.kde.plasma.panelspacer");

var toggle = top.addWidget("org.kde.plasma.icon");
toggle.currentConfigGroup = ["General"];
toggle.writeConfig("url", NORD_TOGGLE_URL);

top.addWidget("org.kde.plasma.systemtray");

// ---------- dock ----------
var dock = new Panel();
dock.location = "bottom";
dock.height = 56;
dock.lengthMode = "fit";
dock.alignment = "center";
dock.hiding = "dodgewindows";
dock.floating = true;

var tasks = dock.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", NORD_LAUNCHERS.join(","));
tasks.writeConfig("showOnlyCurrentScreen", true);
tasks.writeConfig("maxStripes", 1);
tasks.writeConfig("iconSpacing", 2);
tasks.writeConfig("indicateAudioStreams", true);
tasks.writeConfig("groupedTaskVisualization", 1); // click a group -> show thumbnails

dock.addWidget("org.kde.plasma.marginsseparator");
dock.addWidget("org.kde.plasma.trash");

// ---------- wallpaper ----------
desktops().forEach(function (d) {
    d.wallpaperPlugin = "org.kde.image";
    d.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    d.writeConfig("Image", NORD_WALLPAPER);
    d.writeConfig("FillMode", 2); // scaled & cropped
});

// install.sh reads this line to find the panel ids
print("NORD_PANELS " + top.id + " " + dock.id);
