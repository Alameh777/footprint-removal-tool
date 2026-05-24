from modules.base import BaseModule, ModuleResult, Status

_REMOVAL_LINKS = [
    ("Google - remove personal info from Search", "https://removecontent.google.com/search/results/personal-info"),
    ("Google - Right to be Forgotten (EU/UK)", "https://reportcontent.google.com/forms/rtbf"),
    ("Google - download all your data (Takeout)", "https://takeout.google.com/"),
    ("Google - delete your Google account", "https://myaccount.google.com/deleteaccount"),
    ("Bing - content removal request", "https://www.bing.com/webmaster/tools/contentremoval"),
    ("Facebook/Meta - request data deletion", "https://www.facebook.com/help/contact/305593639690033"),
    ("Twitter/X - privacy data request", "https://twitter.com/en/privacy/inquiry"),
    ("LinkedIn - close your account", "https://www.linkedin.com/psettings/account-management"),
    ("Instagram - delete your account", "https://www.instagram.com/accounts/remove/request/permanent/"),
    ("TikTok - delete your account", "https://www.tiktok.com/setting"),
    ("Reddit - request data deletion", "https://www.reddit.com/settings/account"),
    ("Snapchat - delete your account", "https://accounts.snapchat.com/accounts/delete_account"),
    ("Apple - request data deletion", "https://privacy.apple.com/"),
    ("Amazon - close your account", "https://www.amazon.com/gp/help/customer/display.html?nodeId=GDK92DNLSGWTV6MP"),
    ("Spotify - delete your account", "https://support.spotify.com/article/close-account/"),
    ("Dropbox - delete your account", "https://www.dropbox.com/account/delete"),
]


class GoogleRemovalModule(BaseModule):
    name = "Removal Request Links"
    category = "removal"

    async def run(self, email: str, dry_run: bool = False) -> ModuleResult:
        manual_steps = [f"{name}:\n  {url}" for name, url in _REMOVAL_LINKS]
        return ModuleResult(
            module_name=self.name,
            category=self.category,
            status=Status.MANUAL_REQUIRED,
            findings=[f"Generated {len(_REMOVAL_LINKS)} removal/deletion links across major platforms"],
            manual_steps=manual_steps,
        )
