from abc import ABC, abstractmethod


class ShareMedia(ABC):
    @abstractmethod
    def media(self):
        "media for sharing"


class Email(ShareMedia):
    def media(self):
        return "share via email"


class OneDrive(ShareMedia):
    def media(self):
        return "share via OneDrive"


class SocialMedia(ShareMedia):
    def media(self):
        return "share via socials"


class PhoneCameraApp(ABC):

    def take(self):
        return "taking a photo"

    @abstractmethod
    def edit(self):
        return "Editting a photo"

    def save(self):
        return "saving photo"

    def share(self, sharemethod: ShareMedia):
        return sharemethod.media()


class HuaweiApp(PhoneCameraApp):
    def edit(self):
        return "Editting Chima style"


class AndroidApp(PhoneCameraApp):
    def edit(self):
        return "Editting samsunglike style"


class IOSApp(PhoneCameraApp):
    def edit(self):
        return "Editting jobs style"


huaweihealth = IOSApp()
print(huaweihealth.edit())
