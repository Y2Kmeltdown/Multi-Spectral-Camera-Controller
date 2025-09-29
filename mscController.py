import threading
import requests
import json
import pathlib
from io import BytesIO
from typing import Any

class cameraObject():
    def __init__(self):
        self._filename = None
        self._metadata = None
        self._data = None

    @property
    def filename(self):
        return self._filename

    @filename.setter
    def filename(self, value):
        if not isinstance(value, pathlib.Path) and not isinstance(value, str):
            raise TypeError("Filename must be a Path or string object")
    
        if isinstance(value, str):
            value = pathlib.Path(value)
        self._filename = value

    @property
    def metadata(self):
        return self._metadata
    
    @metadata.setter
    def metadata(self, value):
        if not isinstance(value, dict):
            raise TypeError("Metadata must be a dictionary")
        self._metadata = value

    @property
    def data(self):
        return self._data
    
    @data.setter
    def data(self, value):
        if not isinstance(value, bytes) and not isinstance(value, bytearray):
            raise TypeError("Data must be bytes or bytearray")
        self._data = value

    def savePicture(self, location:str|pathlib.Path):
        filePath = str(location) + str(self.filename)

        with open(filePath, "wb") as f:
            if self.data is not None:
                f.write(self.data)

class multiSpectralCameraHandler(threading.Thread):
    def __init__(
            self, 
            cameraIP:str,
            #configuration: PySide6.QtQml.QQmlPropertyMap,
            #msc_image_provider: mscImageProvider,
            #recorder: mscRecorder
            ):
        super().__init__(daemon=True)
        #self.configuration = configuration
        #self.mscImageProvider = msc_image_provider
        #self.recorder = recorder
        self.cameraIP = cameraIP

        self.cameraDict = {
            "1": cameraObject(),
            "2": cameraObject(),
            "3": cameraObject(),
            "4": cameraObject(),
            "5": cameraObject(),
        }

        

    def capture(
        self,
        anti_sat:bool|None = None, 
        block:bool|None = None, 
        detect_panel:bool|None = None,
        preview:bool|None = None,
        cache_jpeg:int|None = None, 
        cache_raw:int|None = None,
        store_capture:bool|None = None, 
        use_post_capture_state:bool|None = None
        ) -> dict[str, Any]:
        
        request_string = "http://" + self.cameraIP + "/capture"
        argument_list = []

        if anti_sat is not None:
            if anti_sat:
                argument_list.append("anti_sat=true")
            else:
                argument_list.append("anti_sat=false")
        
        if block is not None:
            if block:
                argument_list.append("block=true")
            else:
                argument_list.append("block=false")
        
        if detect_panel is not None:
            if detect_panel:
                argument_list.append("detect_panel=true")
            else:
                argument_list.append("detect_panel=false")

        if preview is not None:
            if preview:
                argument_list.append("preview=true")
            else:
                argument_list.append("preview=false")

        if cache_jpeg is not None:
            argument_list.append(f"cache_jpeg={cache_jpeg}")

        if cache_raw is not None:
            argument_list.append(f"cache_raw={cache_raw}")

        if store_capture is not None:
            if store_capture:
                argument_list.append("store_capture=true")
            else:
                argument_list.append("store_capture=false")

        if use_post_capture_state is not None:
            if use_post_capture_state:
                argument_list.append("use_post_capture_state=true")
            else:
                argument_list.append("use_post_capture_state=false")
        
        if argument_list:
            if len(argument_list) > 1:
                argument_string = "&".join(argument_list)
            else:
                argument_string = argument_list[0]
            request_string = request_string + "?" + argument_string

        data = requests.get(request_string)
        json_string = data.content.decode('utf-8')
        mscCaptureData = json.loads(json_string)
        return mscCaptureData

    def getPictureData(
        self,
        camera:str,
        pictureLocation:str
    ):
        request_string = "http://" + self.cameraIP + pictureLocation
        data = requests.get(request_string)
        self.cameraDict[camera].filename = pathlib.Path(pictureLocation).name
        self.cameraDict[camera].data = data.content

    def run(self):

        while True:
            pass
        pass

    def savePictures(self, location):
        for key, value in self.cameraDict.items():
            value.savePicture(location)

if __name__ == "__main__":
    mscCam = multiSpectralCameraHandler("192.168.10.254")
    mscData = mscCam.capture(block=True, cache_jpeg=31, store_capture=False)
    for key, value in mscData["jpeg_cache_path"].items():
        mscCam.getPictureData(key, value)
    mscCam.savePictures("")
