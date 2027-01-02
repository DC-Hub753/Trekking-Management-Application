from pathlib import Path
from secrets import token_hex
from io import BytesIO
from flask import current_app, request, send_from_directory
from PIL import Image, ImageOps, UnidentifiedImageError

def save_cover():
    upload=request.files.get("cover")
    if not upload or not upload.filename:
        return None
    data=upload.read(5*1024*1024+1)
    if len(data)>5*1024*1024:
        raise ValueError("Image exceeds 5 MB")
    try:
        with Image.open(BytesIO(data)) as image:
            if image.format not in ("JPEG","PNG","WEBP") or image.width*image.height>24000000:
                raise ValueError("Invalid image")
            image=ImageOps.exif_transpose(image).convert("RGB")
            image.thumbnail((1600,1200))
            directory=Path(current_app.instance_path)/"covers"
            directory.mkdir(exist_ok=True)
            name=token_hex(16)+".webp"
            image.save(directory/name,"WEBP",quality=82)
            return name
    except (UnidentifiedImageError,OSError,Image.DecompressionBombError) as error:
        raise ValueError("Use a valid JPEG, PNG or WebP") from error

def cover_file(name):
    from flask import abort
    from flask_login import current_user
    from models import Trek, Staff, Admin
    trek=Trek.query.filter_by(cover=name).first()
    if trek and trek.approval!="Approved":
        actor=current_user._get_current_object()
        if not isinstance(actor,Admin) and not (isinstance(actor,Staff) and trek.creator_id==actor.id):
            abort(404)
    return send_from_directory(Path(current_app.instance_path)/"covers",name)
