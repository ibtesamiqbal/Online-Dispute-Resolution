# ODR Frontend (Flutter Web)

This is the Flutter Web frontend for the ODR Project. For full end-to-end setup, see the root README.

### Quick Start

1) Set backend base URL (optional if using dart-define):
- In `lib/main.dart`, confirm the default base URL points to your backend, e.g.:
```dart
defaultValue: 'http://<your-ip>:8000',
```

2) Run in Chrome:
```powershell
flutter pub get
flutter run -d chrome --dart-define=BASE_URL=http://<your-ip>:8000
```

### Notes
- This app uses `dart:html`, so target Flutter Web.
- Login, create case, upload two files, and generate solutions.
