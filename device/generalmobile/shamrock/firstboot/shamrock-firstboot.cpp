// One-time setup for a fresh data partition. Started by init on every boot; it
// returns at once when persist.shamrock.firstboot is already set, and that
// property lives in /data, so a factory reset runs it again. No shell involved.

#include <android-base/file.h>
#include <android-base/logging.h>
#include <android-base/properties.h>
#include <android-base/strings.h>
#include <dirent.h>
#include <fcntl.h>
#include <selinux/selinux.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <unistd.h>

#include <string>
#include <vector>

using android::base::Split;
using android::base::Trim;

namespace {

const char kDone[] = "persist.shamrock.firstboot";

// Runs a program without a shell and returns what it printed.
std::string Run(const std::vector<std::string>& args, const std::string& input = "") {
    int fds[2];
    if (pipe(fds) != 0) return "";
    pid_t pid = fork();
    if (pid == 0) {
        dup2(fds[1], STDOUT_FILENO);
        if (!input.empty()) {
            int in = open(input.c_str(), O_RDONLY);
            if (in < 0) _exit(126);
            dup2(in, STDIN_FILENO);
        }
        close(fds[0]);
        close(fds[1]);
        std::vector<char*> argv;
        for (const auto& a : args) argv.push_back(const_cast<char*>(a.c_str()));
        argv.push_back(nullptr);
        execv(argv[0], argv.data());
        _exit(127);
    }
    close(fds[1]);
    std::string out;
    android::base::ReadFdToString(fds[0], &out);
    close(fds[0]);
    if (pid > 0) waitpid(pid, nullptr, 0);
    return out;
}

std::string Cmd(std::vector<std::string> args, const std::string& input = "") {
    args.insert(args.begin(), "/system/bin/cmd");
    return Run(args, input);
}

void Setting(const std::string& table, const std::string& key, const std::string& value) {
    Cmd({"settings", "put", table, key, value});
}

bool IsDir(const std::string& path) {
    struct stat st;
    return stat(path.c_str(), &st) == 0 && S_ISDIR(st.st_mode);
}

// Gives |path| the owner and SELinux label of the app directory it belongs to.
void Adopt(const std::string& appdir, const std::string& path, mode_t mode) {
    struct stat st;
    if (stat(appdir.c_str(), &st) != 0) return;
    chown(path.c_str(), st.st_uid, st.st_gid);
    chmod(path.c_str(), mode);
    char* context = nullptr;
    if (getfilecon(appdir.c_str(), &context) >= 0) {
        setfilecon(path.c_str(), context);
        freecon(context);
    }
}

void WriteAppFile(const std::string& appdir, const std::string& subdir, const std::string& name,
                  const std::string& content) {
    const std::string dir = appdir + "/" + subdir;
    mkdir(dir.c_str(), 0771);
    Adopt(appdir, dir, 0771);
    const std::string path = dir + "/" + name;
    if (android::base::WriteStringToFile(content, path)) Adopt(appdir, path, 0660);
}

struct Pref {
    std::string name;
    std::string xml;  // the whole element
};

Pref Bool(const std::string& name, bool value) {
    return {name, "<boolean name=\"" + name + "\" value=\"" + (value ? "true" : "false") + "\" />"};
}

Pref Str(const std::string& name, const std::string& value) {
    return {name, "<string name=\"" + name + "\">" + value + "</string>"};
}

// Sets entries in a SharedPreferences file, keeping every other entry.
void SetPrefs(const std::string& package, const std::string& base, const std::string& file,
              const std::vector<Pref>& prefs) {
    const std::string appdir = base + "/" + package;
    if (!IsDir(appdir)) return;
    Cmd({"activity", "force-stop", package});

    std::string old;
    android::base::ReadFileToString(appdir + "/shared_prefs/" + file, &old);
    std::string body;
    std::string skip_until;
    for (const auto& line : Split(old, "\n")) {
        const std::string t = Trim(line);
        if (!skip_until.empty()) {
            if (t.find(skip_until) != std::string::npos) skip_until.clear();
            continue;
        }
        if (t.empty() || t.find("<?xml") == 0 || t == "<map>" || t == "</map>" || t == "<map />") {
            continue;
        }
        bool replaced = false;
        for (const auto& p : prefs) {
            if (t.find("name=\"" + p.name + "\"") == std::string::npos) continue;
            replaced = true;
            if (t.find("<set ") == 0 && t.find("</set>") == std::string::npos) skip_until = "</set>";
        }
        if (!replaced) body += line + "\n";
    }
    std::string out = "<?xml version='1.0' encoding='utf-8' standalone='yes' ?>\n<map>\n" + body;
    for (const auto& p : prefs) out += "    " + p.xml + "\n";
    out += "</map>\n";
    WriteAppFile(appdir, "shared_prefs", file, out);
}

void DeviceSettings() {
    Setting("secure", "show_rotation_suggestions", "0");
    Setting("system", "accelerometer_rotation", "0");
    Setting("secure", "lockdown_in_power_menu", "1");
    Setting("global", "window_animation_scale", "1");
    Setting("global", "transition_animation_scale", "1");
    Setting("global", "animator_duration_scale", "1");
    Setting("global", "auto_time_zone", "0");
    Cmd({"alarm", "set-timezone", "Europe/Istanbul"});

    // Default font and icon shape, gesture navigation, no assistant corner lines.
    for (const auto& line : Split(Cmd({"overlay", "list"}), "\n")) {
        const std::string t = Trim(line);
        if (t.find("[x] com.android.theme.") == 0) {
            Cmd({"overlay", "disable", "--user", "0", t.substr(4)});
        }
    }
    Cmd({"settings", "delete", "secure", "theme_customization_overlay_packages"});
    for (const char* mode : {"threebutton", "twobutton"}) {
        Cmd({"overlay", "disable", "--user", "0",
             std::string("com.android.internal.systemui.navbar.") + mode});
    }
    Cmd({"overlay", "enable", "--user", "0", "com.android.internal.systemui.navbar.gestural"});
    Setting("secure", "navigation_mode", "2");
    Cmd({"device_config", "put", "systemui", "assist_handles_behavior_mode", "OFF"});
    Setting("secure", "assist_gesture_enabled", "0");

    const std::string gms = "com.google.android.gms/";
    for (const char* c : {".nearby.sharing.main.MainActivity",
                          ".nearby.sharing.main.SettingsMainActivity",
                          ".auth.proximity.multidevice.SettingsMaterialNextActivity"}) {
        Cmd({"package", "enable", gms + c});
    }
    Cmd({"package", "disable", "--user", "0", gms + ".app.settings.GoogleSettingsActivity"});
}

// Settings > System > Rules, and section labels in Settings search.
void SettingsIntelligence() {
    const std::string pkg = "com.google.android.settings.intelligence";
    std::vector<Pref> flags = {Bool("SearchGrouping__is_grouping_result_enabled", true)};
    for (const char* f : {"enable_naive_bootstrap_scheduler", "enable_wifi_driven_bootstrap",
                          "is_action_notifications_enabled", "is_activities_enabled",
                          "is_collection_enabled", "is_debug_enabled",
                          "is_device_pregrant_background_location_permission_allowed",
                          "is_feedback_enabled", "is_inference_notifications_enabled",
                          "is_logging_enabled", "is_manual_location_rule_adding_enabled",
                          "is_module_enabled", "is_routine_inference_enabled",
                          "is_routineless_user_heuristic_enabled", "is_slices_enabled",
                          "is_suggest_space_enabled", "squash_provider_init_errors"}) {
        flags.push_back(Bool(std::string("RoutinesPrototype__") + f, true));
    }
    SetPrefs(pkg, "/data/user/0", "SettingsGoogleIntelligenceSharedPrefFile.xml", flags);

    const std::string util = pkg + ".modules.routines.impl.util.";
    SetPrefs(pkg, "/data/user/0", pkg + ".modules.routines.PREFERENCE_FILE_KEY.xml",
             {Bool(util + "ENABLE_ROUTINE_INFERENCE", true),
              Bool(util + "PREFERENCE_KEY_IS_LOCATION_CONSENT_CHANGED_BY_USER", true),
              Bool(util + "PREFERENCE_KEY_IS_LOCATION_GRANTED_EXPLICATLY", true)});
    for (const char* c : {"RoutinesSettingsActivity", "RoutineEditActivity", "ChooseWifiActivity"}) {
        Cmd({"package", "enable", pkg + "/" + pkg + ".modules.routines.impl.settings." + c});
    }
}

// No app suggestions in the drawer or the dock.
void AppSuggestions() {
    SetPrefs("com.google.android.as", "/data/user/0", "echo_shared_prefs.xml",
             {Bool("echo_pref_key_all_apps_suggestions_enabled", false),
              Bool("echo_pref_key_hotseat_suggestions_enabled", false)});
}

// Gboard starts with the Turkish Q layout.
void Keyboard() {
    const std::string pkg = "com.google.android.inputmethod.latin";
    const std::string file = pkg + "_preferences.xml";
    SetPrefs(pkg, "/data/user_de/0", file,
             {Str("current_input_method_entry", "tr:turkish_q"),
              Str("enabled_input_method_entries", "tr:turkish_q"),
              Str("enabled_ime_language_tags", "tr"),
              {"enable_reason_tr_turkish_q",
               "<int name=\"enable_reason_tr_turkish_q\" value=\"2\" />"},
              Bool("tr", true),
              {"previously_enabled_entries",
               "<set name=\"previously_enabled_entries\"><string>tr</string></set>"}});
    SetPrefs(pkg, "/data/user/0", file, {Str("current_input_method_entry", "tr:turkish_q")});
}

// Skips the gallery's welcome sheet. Writing UserConsent accepts its terms,
// face grouping included, on the owner's behalf.
void GalleryWelcome() {
    const std::string appdir = "/data/user/0/com.google.android.apps.photosgo";
    if (!IsDir(appdir) || access((appdir + "/files/UserConsent.pb").c_str(), F_OK) == 0) return;
    WriteAppFile(appdir, "files", "UserConsent.pb", std::string("\x08\x03\x10\x01", 4));
    WriteAppFile(appdir, "files", "FirstTimeAppOpen.pb", std::string("\x08\x01", 2));
}

// Apps the flashable zip copied to /data (SHAMROCK_EXTRA_APPS): one folder per app.
const char kPreload[] = "/data/shamrock_preload";

std::vector<std::string> List(const std::string& dir) {
    std::vector<std::string> names;
    if (DIR* d = opendir(dir.c_str())) {
        while (dirent* e = readdir(d)) {
            if (e->d_name[0] != '.') names.push_back(e->d_name);
        }
        closedir(d);
    }
    return names;
}

// Installs one app (base and splits) and removes its files when that worked.
void InstallApp(const std::string& dir) {
    const std::string created = Cmd({"package", "install-create", "-r"});
    const size_t open_at = created.find('['), close_at = created.find(']');
    if (open_at == std::string::npos || close_at == std::string::npos) {
        LOG(ERROR) << "no install session for " << dir << ": " << created;
        return;
    }
    const std::string session = created.substr(open_at + 1, close_at - open_at - 1);
    for (const auto& apk : List(dir)) {
        const std::string path = dir + "/" + apk;
        struct stat st;
        if (stat(path.c_str(), &st) != 0) continue;
        Cmd({"package", "install-write", "-S", std::to_string(st.st_size), session, apk, "-"}, path);
    }
    const std::string result = Trim(Cmd({"package", "install-commit", session}));
    LOG(INFO) << "install " << dir << ": " << result;
    if (result.find("Success") != 0) {
        Cmd({"package", "install-abandon", session});
        return;
    }
    for (const auto& apk : List(dir)) unlink((dir + "/" + apk).c_str());
    rmdir(dir.c_str());
}

void InstallPreloaded() {
    for (const auto& app : List(kPreload)) InstallApp(std::string(kPreload) + "/" + app);
    rmdir(kPreload);
}

}  // namespace

int main(int, char** argv) {
    android::base::InitLogging(argv, android::base::LogdLogger(android::base::SYSTEM));
    if (android::base::GetBoolProperty(kDone, false)) {
        InstallPreloaded();
        return 0;
    }
    LOG(INFO) << "first boot setup";
    sleep(10);  // let the first screen settle
    DeviceSettings();
    SettingsIntelligence();
    AppSuggestions();
    Keyboard();
    GalleryWelcome();
    android::base::SetProperty(kDone, "1");
    InstallPreloaded();
    LOG(INFO) << "done";
    return 0;
}
