import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:file_picker/file_picker.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:flutter/foundation.dart';
import 'dart:html' as html;

// ---------------- CONFIG ----------------
class AppConfig {
  static const String baseUrl = String.fromEnvironment(
    'BASE_URL',
    defaultValue: 'http://192.168.10.8:8000',
  );
  static const String apiPrefix = '/api';
}
// ----------------------------------------

void main() {
  runApp(const OdrApp());
}

class OdrApp extends StatelessWidget {
  const OdrApp({super.key});
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'ODR Frontend',
      theme: ThemeData(useMaterial3: true, colorSchemeSeed: Colors.indigo),
      home: const SplashScreen(),
      routes: {
        '/login': (_) => const LoginScreen(),
        '/register': (_) => const RegisterScreen(),
        '/dashboard': (_) => const DashboardScreen(),
      },
    );
  }
}

// ----------------- Session -----------------
class Session {
  static const _key = 'odr_jwt';
  static Future<void> saveToken(String token) async {
    final sp = await SharedPreferences.getInstance();
    await sp.setString(_key, token);
  }

  static Future<String?> getToken() async {
    final sp = await SharedPreferences.getInstance();
    return sp.getString(_key);
  }

  static Future<void> clear() async {
    final sp = await SharedPreferences.getInstance();
    await sp.remove(_key);
  }
}

// ----------------- API Service --------------
class ApiService {
  final String root = AppConfig.baseUrl;
  final String prefix = AppConfig.apiPrefix;

  Uri _u(String path) {
    final p = path.startsWith('/') ? path : '/$path';
    return Uri.parse('$root$prefix$p');
  }

  Future<Map<String, String>> _authHeaders() async {
    final t = await Session.getToken();
    final h = <String, String>{'Accept': 'application/json'};
    if (t != null) h['Authorization'] = 'Bearer $t';
    return h;
  }

  // Auth
  Future<void> login(String email, String password) async {
    final r = await http.post(
      _u('/auth/login'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'email': email, 'password': password}),
    );
    final data = _parseJson(r);
    final token = data['access_token'] ?? data['token'];
    if (token == null) throw Exception('No token in response');
    await Session.saveToken(token.toString());
  }

  Future<void> register(String name, String email, String password) async {
    final r = await http.post(
      _u('/auth/register'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'name': name, 'email': email, 'password': password}),
    );
    _parseJson(r);
  }

  Future<Map<String, dynamic>> me() async {
    final h = await _authHeaders();
    final r = await http.get(_u('/users/me'), headers: h);
    return _parseJson(r);
  }

  // Case creation
  Future<Map<String, dynamic>> createCase({
    required String title,
    required String partyA,
    required String partyB,
    String description = '',
  }) async {
    final h = await _authHeaders();
    final body = {
      'title': title,
      'party_a_id': partyA,
      'party_b_id': partyB,
      'description': description,
    };
    final r = await http.post(
      _u('/cases'),
      headers: {...h, 'Content-Type': 'application/json'},
      body: jsonEncode(body),
    );
    return _parseJson(r);
  }

  // Upload file (multipart). For Flutter Web, use bytes.
  Future<Map<String, dynamic>> uploadFile({
    required String caseId,
    required PlatformFile file,
    String party = "A",
  }) async {
    final token = await Session.getToken();
    final uri = _u('/files/upload');
    final req = http.MultipartRequest('POST', uri);
    if (token != null) req.headers['Authorization'] = 'Bearer $token';
    req.fields['case_id'] = caseId;
    req.fields['party'] = party;

    if (kIsWeb) {
      req.files.add(
        http.MultipartFile.fromBytes('f', file.bytes!, filename: file.name),
      );
    } else {
      req.files.add(await http.MultipartFile.fromPath('f', file.path!));
    }

    final streamed = await req.send();
    final res = await http.Response.fromStream(streamed);
    return _parseJson(res);
  }

  // Generate solutions
  Future<Map<String, dynamic>> generateSolutions({
    required String caseId,
    String? instructions,
  }) async {
    final h = await _authHeaders();
    final body = {'case_id': caseId, 'instructions': instructions ?? ''};
    final r = await http.post(
      _u('/generate/solutions'),
      headers: {...h, 'Content-Type': 'application/json'},
      body: jsonEncode(body),
    );
    return _parseJson(r);
  }

  // Lawyers
  Future<List<dynamic>> listLawyers() async {
    final h = await _authHeaders();
    final r = await http.get(_u('/lawyers'), headers: h);
    return _parseMaybeList(r);
  }

  // Helpers
  Map<String, dynamic> _parseJson(http.Response r) {
    if (r.statusCode >= 200 && r.statusCode < 300) {
      if (r.body.isEmpty) return {};
      return jsonDecode(r.body) as Map<String, dynamic>;
    }
    throw Exception('HTTP ${r.statusCode}: ${r.body}');
  }

  List<dynamic> _parseMaybeList(http.Response r) {
    if (r.statusCode >= 200 && r.statusCode < 300) {
      if (r.body.isEmpty) return [];
      final v = jsonDecode(r.body);
      if (v is List) return v;
      if (v is Map && v.values.first is List) return v.values.first as List;
      return [];
    }
    throw Exception('HTTP ${r.statusCode}: ${r.body}');
  }
}

// ----------------- UI Screens -----------------
class SplashScreen extends StatefulWidget {
  const SplashScreen({super.key});
  @override
  State<SplashScreen> createState() => _SplashScreenState();
}

class _SplashScreenState extends State<SplashScreen> {
  final api = ApiService();
  @override
  void initState() {
    super.initState();
    _init();
  }

  Future<void> _init() async {
    final token = await Session.getToken();
    if (token != null) {
      try {
        await api.me();
        if (mounted) Navigator.pushReplacementNamed(context, '/dashboard');
        return;
      } catch (_) {}
    }
    if (mounted) Navigator.pushReplacementNamed(context, '/login');
  }

  @override
  Widget build(BuildContext context) =>
      const Scaffold(body: Center(child: CircularProgressIndicator()));
}

// ---------- Login ----------
class LoginScreen extends StatefulWidget {
  const LoginScreen({super.key});
  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final emailC = TextEditingController();
  final passC = TextEditingController();
  final api = ApiService();
  String status = '';
  bool loading = false;

  Future<void> _login() async {
    setState(() {
      status = '';
      loading = true;
    });
    try {
      await api.login(emailC.text.trim(), passC.text);
      if (!mounted) return;
      Navigator.pushReplacementNamed(context, '/dashboard');
    } catch (e) {
      setState(() {
        status = 'Login failed: $e';
        loading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('ODR — Login')),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 480),
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                TextField(
                  controller: emailC,
                  decoration: const InputDecoration(labelText: 'Email'),
                ),
                const SizedBox(height: 8),
                TextField(
                  controller: passC,
                  obscureText: true,
                  decoration: const InputDecoration(labelText: 'Password'),
                ),
                const SizedBox(height: 12),
                ElevatedButton(
                  onPressed: loading ? null : _login,
                  child:
                      loading
                          ? const CircularProgressIndicator()
                          : const Text('Login'),
                ),
                const SizedBox(height: 8),
                TextButton(
                  onPressed: () => Navigator.pushNamed(context, '/register'),
                  child: const Text('Register'),
                ),
                const SizedBox(height: 8),
                Text(status, style: const TextStyle(color: Colors.red)),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

// ---------- Register ----------
class RegisterScreen extends StatefulWidget {
  const RegisterScreen({super.key});
  @override
  State<RegisterScreen> createState() => _RegisterScreenState();
}

class _RegisterScreenState extends State<RegisterScreen> {
  final nameC = TextEditingController();
  final emailC = TextEditingController();
  final passC = TextEditingController();
  final api = ApiService();
  String status = '';
  bool loading = false;

  Future<void> _register() async {
    setState(() {
      loading = true;
      status = '';
    });
    try {
      await api.register(nameC.text.trim(), emailC.text.trim(), passC.text);
      if (mounted) {
        Navigator.pop(context);
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Registered. Please login.')),
        );
      }
    } catch (e) {
      setState(() {
        status = 'Register failed: $e';
        loading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Register')),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 480),
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                TextField(
                  controller: nameC,
                  decoration: const InputDecoration(labelText: 'Name'),
                ),
                const SizedBox(height: 8),
                TextField(
                  controller: emailC,
                  decoration: const InputDecoration(labelText: 'Email'),
                ),
                const SizedBox(height: 8),
                TextField(
                  controller: passC,
                  obscureText: true,
                  decoration: const InputDecoration(labelText: 'Password'),
                ),
                const SizedBox(height: 12),
                ElevatedButton(
                  onPressed: loading ? null : _register,
                  child:
                      loading
                          ? const CircularProgressIndicator()
                          : const Text('Register'),
                ),
                const SizedBox(height: 8),
                Text(status, style: const TextStyle(color: Colors.red)),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

// ---------- Dashboard ----------
class DashboardScreen extends StatefulWidget {
  const DashboardScreen({super.key});
  @override
  State<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  int idx = 0;
  final tabs = const [NewCaseTab(), LawyersTab(), ProfileTab()];
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('ODR Dashboard')),
      body: tabs[idx],
      bottomNavigationBar: NavigationBar(
        selectedIndex: idx,
        onDestinationSelected: (i) => setState(() => idx = i),
        destinations: const [
          NavigationDestination(icon: Icon(Icons.add), label: 'New Case'),
          NavigationDestination(icon: Icon(Icons.gavel), label: 'Lawyers'),
          NavigationDestination(icon: Icon(Icons.person), label: 'Profile'),
        ],
      ),
    );
  }
}

// ---------- New Case Tab ----------
class NewCaseTab extends StatefulWidget {
  const NewCaseTab({super.key});
  @override
  State<NewCaseTab> createState() => _NewCaseTabState();
}

class _NewCaseTabState extends State<NewCaseTab> {
  final api = ApiService();
  PlatformFile? fileA;
  PlatformFile? fileB;
  String? caseId;
  String status = '';

  Future<void> pickFile(bool isA) async {
    final res = await FilePicker.platform.pickFiles(
      type: FileType.custom,
      allowedExtensions: ['pdf', 'png', 'jpg', 'jpeg', 'docx'],
      withData: true,
    );
    if (res != null && res.files.isNotEmpty) {
      setState(() {
        if (isA) {
          fileA = res.files.first;
        } else {
          fileB = res.files.first;
        }
      });
    }
  }

  Future<void> uploadFiles() async {
    if (fileA == null || fileB == null) {
      setState(() => status = 'Please select files for both parties.');
      return;
    }
    setState(() => status = 'Uploading...');
    try {
      final created = await api.createCase(
        title: 'Generated Case',
        partyA: 'PartyA',
        partyB: 'PartyB',
      );
      caseId = (created['_id'] ?? created['id']).toString();

      await api.uploadFile(caseId: caseId!, file: fileA!, party: "A");
      await api.uploadFile(caseId: caseId!, file: fileB!, party: "B");

      setState(() => status = 'Files uploaded. Case ID: $caseId');
    } catch (e) {
      setState(() => status = 'Error: $e');
    }
  }

  Future<void> generate() async {
    if (caseId == null) {
      setState(() => status = 'Upload files first.');
      return;
    }
    setState(() => status = 'Generating...');
    try {
      final res = await api.generateSolutions(caseId: caseId!);
      final text = res.toString();
      if (!mounted) return;
      showDialog(
        context: context,
        builder:
            (_) => AlertDialog(
              title: const Text('Generated Solutions'),
              content: SingleChildScrollView(child: Text(text)),
              actions: [
                TextButton(
                  onPressed: () => Navigator.pop(context),
                  child: const Text('Close'),
                ),
                ElevatedButton.icon(
                  onPressed: () {
                    downloadSolution(
                      text,
                      filename: "case_${caseId}_solutions.txt",
                    );
                  },
                  icon: const Icon(Icons.download),
                  label: const Text("Download"),
                ),
              ],
            ),
      );
      setState(() => status = 'Done.');
    } catch (e) {
      setState(() => status = 'Error: $e');
    }
  }

  @override
  Widget build(BuildContext context) {
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        Row(
          children: [
            ElevatedButton.icon(
              onPressed: () => pickFile(true),
              icon: const Icon(Icons.upload_file),
              label: const Text("Pick File A"),
            ),
            const SizedBox(width: 8),
            Expanded(child: Text(fileA?.name ?? 'No file A selected')),
          ],
        ),
        const SizedBox(height: 12),
        Row(
          children: [
            ElevatedButton.icon(
              onPressed: () => pickFile(false),
              icon: const Icon(Icons.upload_file),
              label: const Text("Pick File B"),
            ),
            const SizedBox(width: 8),
            Expanded(child: Text(fileB?.name ?? 'No file B selected')),
          ],
        ),
        const SizedBox(height: 16),
        ElevatedButton(
          onPressed: uploadFiles,
          child: const Text('Upload Both Files'),
        ),
        const SizedBox(height: 16),
        ElevatedButton(
          onPressed: generate,
          child: const Text('Generate Solutions'),
        ),
        const SizedBox(height: 16),
        Text(status, style: const TextStyle(color: Colors.blue)),
      ],
    );
  }
}

// ---------- Lawyers Tab ----------
class LawyersTab extends StatefulWidget {
  const LawyersTab({super.key});
  @override
  State<LawyersTab> createState() => _LawyersTabState();
}

class _LawyersTabState extends State<LawyersTab> {
  final api = ApiService();
  List<dynamic> lawyers = [];
  String status = 'Loading...';

  Future<void> _load() async {
    setState(() => status = 'Loading...');
    try {
      final data = await api.listLawyers();
      setState(() {
        lawyers = data;
      });
    } catch (e) {
      setState(() => status = 'Error: $e');
    }
  }

  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  Widget build(BuildContext context) {
    if (lawyers.isEmpty) return Center(child: Text(status));
    return RefreshIndicator(
      onRefresh: _load,
      child: ListView.builder(
        itemCount: lawyers.length,
        itemBuilder: (_, i) {
          final l = lawyers[i] as Map<String, dynamic>;
          return ListTile(
            leading: const Icon(Icons.gavel),
            title: Text(l['name'] ?? 'Lawyer'),
            subtitle: Text(l['email'] ?? ''),
          );
        },
      ),
    );
  }
}

// ---------- Profile Tab ----------
class ProfileTab extends StatefulWidget {
  const ProfileTab({super.key});
  @override
  State<ProfileTab> createState() => _ProfileTabState();
}

class _ProfileTabState extends State<ProfileTab> {
  final api = ApiService();
  Map<String, dynamic>? me;
  String status = 'Loading...';

  Future<void> _load() async {
    try {
      final d = await api.me();
      setState(() {
        me = d;
        status = '';
      });
    } catch (e) {
      setState(() => status = 'Error: $e');
    }
  }

  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  Widget build(BuildContext context) {
    if (me == null) return Center(child: Text(status));
    return Padding(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('Name: ${me!['name'] ?? ''}'),
          Text('Email: ${me!['email'] ?? ''}'),
          const SizedBox(height: 20),
          ElevatedButton(
            onPressed: () async {
              await Session.clear();
              if (mounted) {
                Navigator.pushNamedAndRemoveUntil(
                  context,
                  '/login',
                  (_) => false,
                );
              }
            },
            child: const Text('Logout'),
          ),
        ],
      ),
    );
  }
}

// ---------- Download Utility ----------
void downloadSolution(String text, {String filename = 'solution.txt'}) {
  if (kIsWeb) {
    final blob = html.Blob([text]);
    final url = html.Url.createObjectUrlFromBlob(blob);
    final anchor =
        html.AnchorElement(href: url)
          ..setAttribute("download", filename)
          ..click();
    html.Url.revokeObjectUrl(url);
  }
}
