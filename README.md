# eNuts

**eNuts is a desktop companion application for interacting with Android
devices, capturing gameplay activity, and building structured data from
visual and user-interaction experiences.**

It brings device connectivity, live visual streaming, recording, and
game-related data processing together in one application.

The goal is to provide a unified workspace where users can interact with
their devices, capture meaningful activity, and develop reusable data for
analysis and future automation.

## What eNuts Offers

### Device Connectivity and Live Interaction

Connect Android devices and work with their live display through the
application.

- Discover and select connected devices.
- View the device's live screen.
- Interact with the device through supported input events.
- Work with device streaming and communication services.

### Gameplay Recording

Capture device activity together with associated user interactions.

The KGRecorder is intended to preserve synchronized visual and interaction
information, making recordings useful beyond ordinary video playback.

Its recording workflow is designed around individual recording sessions
rather than treating recordings as an unstructured collection of video files.

### Visual Annotation and Playback

eNuts includes a playback-oriented interface intended to support visual
inspection and annotation workflows.

The current Annotator page provides the playback-oriented foundation.
Dedicated annotation functionality and stream integration remain areas for
further development.

### Game Object Recognition and Classification

The application includes reusable game-object processing capabilities.

These include:

- Object detection.
- Object classification.
- Object categorization and taxonomy.
- Object persistence and record management.
- Vocabulary and game-related object information.
- Detector integration, including YOLO-based functionality.

These capabilities provide a foundation for turning visual game activity
into structured information.

### A Unified Application Workspace

eNuts brings its capabilities together through a desktop interface with
dedicated application pages and device-oriented workflows.

Its navigation includes:

- Dashboard.
- Devices.
- Tools.
- Annotator.
- KGRecorder.
- Settings.

The application also provides configurable themes and reusable interface
components.

## The Idea Behind eNuts

Games produce more than images on a screen. They contain objects, events,
interactions, states, and relationships that can be observed and recorded.

eNuts aims to make those experiences accessible as structured information.

By combining device interaction, visual capture, recording, and object
processing, the application provides a foundation for:

- Studying gameplay and game behavior.
- Capturing reproducible gameplay sessions.
- Building structured game-object datasets.
- Connecting visual observations with user interactions.
- Developing tools and workflows for future game analysis and automation.

The long-term direction is to make eNuts a flexible environment for
capturing, understanding, and working with game-related activity.

## Project Documentation

Project development and maintenance documentation is maintained separately
from this application overview.

- `.project/readme.md` — Project governance and agent collaboration workflow.
- `.project/inventory.md` — Source-code and resource inventory.
- `.project/buildKnowledge.md` — Accumulated technical knowledge.
- `.project/codingStandards.md` — Naming conventions and coding style.
- `.project/documentationStandards.md` — Documentation organization.
- `.docs/` — Source-code and component documentation.
- `.test/` — Automated tests and supporting fixtures.

Refer to `.project/readme.md` before performing project maintenance or
implementation work.