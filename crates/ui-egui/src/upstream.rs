//! Services of the original project: update feed, usage statistics, problem reports, the model
//! workshop, documentation and community links. The apps Muon CAD ships build without the
//! `upstream-services` feature, so they neither show nor reach any of them; the library's own tests
//! keep it on to cover the code.

pub const SERVICES: bool = cfg!(feature = "upstream-services");

/// An address of the original project, or one that can never resolve (RFC 2606) without it.
macro_rules! url {
    ($url:literal) => {
        if crate::upstream::SERVICES { $url } else { "https://upstream.invalid/" }
    };
}
pub(crate) use url;

/// Run with the feature off, as the shipped apps build the library:
/// `cargo test -p solidcraft-ui-egui --no-default-features --features solidcore,mesh-convert,cadir
/// --lib upstream`.
#[cfg(all(test, not(feature = "upstream-services")))]
mod tests {
    use std::path::Path;

    const UNRESOLVABLE: &str = "https://upstream.invalid/";

    #[test]
    fn without_the_feature_every_address_of_the_original_project_is_unresolvable() {
        for address in [
            crate::help::DOCS_URL,
            crate::links::KOFI_URL,
            crate::links::DISCORD_URL,
            crate::update::LATEST_API,
            crate::update::RELEASES_PAGE,
            crate::tickets::api::SERVER,
            crate::workshop::index::INDEX_URL,
        ] {
            assert_eq!(address, UNRESOLVABLE);
        }
        assert!(crate::links::LINKS.is_empty());
        const { assert!(crate::update::STORE_BUILD) };
        for item in ["docs", "version", "report"] {
            assert!(!crate::help::listed(item), "{item}");
        }
    }

    /// The addresses private to their modules: a constant that names one of the original
    /// project's services goes through [`url!`](super::url).
    #[test]
    fn every_constant_naming_the_original_projects_services_is_gated() {
        let hosts =
            ["solidcraft.io", "github.com/tangency-labs", "github.com/bherbruck", "github.com/repos/tangency-labs", "ko-fi.com", "discord.gg"];
        // A 3MF namespace name, written into files and never requested.
        let not_requested = ["FACE_TAGS_NS"];
        let mut gated = 0;
        let mut ungated = Vec::new();
        let mut folders = vec![Path::new(env!("CARGO_MANIFEST_DIR")).join("src")];
        while let Some(folder) = folders.pop() {
            for entry in std::fs::read_dir(folder).into_iter().flatten().flatten() {
                let path = entry.path();
                if path.is_dir() {
                    folders.push(path);
                    continue;
                }
                let name = path.file_name().and_then(|n| n.to_str()).unwrap_or_default();
                if name == "tests.rs" || name.ends_with("_tests.rs") {
                    continue;
                }
                let source = std::fs::read_to_string(&path).unwrap_or_default();
                for line in source.lines().map(str::trim_start) {
                    let constant = ["const ", "pub const ", "pub(crate) const "].iter().any(|start| line.starts_with(start));
                    if constant
                        && line.contains("https://")
                        && hosts.iter().any(|host| line.contains(host))
                        && !not_requested.iter().any(|name| line.contains(name))
                    {
                        if line.contains("upstream::url!(") {
                            gated += 1;
                        } else {
                            ungated.push(format!("{}: {line}", path.display()));
                        }
                    }
                }
            }
        }
        assert!(ungated.is_empty(), "{ungated:#?}");
        // The scan reads the sources it claims to.
        assert!(gated >= 10, "{gated}");
    }
}
