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
