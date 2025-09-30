def is_teacher(user):
    return user.is_authenticated and user.groups.filter(name="Teachers").exists()

def is_student(user):
    return user.is_authenticated and user.groups.filter(name="Students").exists()

def is_commit_owner(request, obj=None):
    if obj is None:
        return True
    return obj.updated_by_id == request.user.id