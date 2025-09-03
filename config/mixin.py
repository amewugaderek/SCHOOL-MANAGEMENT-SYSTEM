

def get_valid_user_session(request) -> Dict[str, Any]:
    result = {
        "user": None,
        "profile": None,
        "role": None,
        "error": None,
    }

    if not request.user.is_authenticated:
        logger.warning("Unauthenticated user attempted to access session data.")
        result["error"] = "Please log in to access this page."
        return result

    user_id = request.session.get("user_id")
    role = request.session.get("role")
    staff_id = request.session.get("staff_id")
    print(f"user:{user_id}, role: {role}, staff:{staff_id}")
    
    # Basic session validation
    if not all([user_id, role, staff_id]):
        logout(request)
        logger.warning("Incomplete session data (missing user_id, role, or staff_id); forcing logout.")
        result["error"] = "Invalid session. Please log in again."
        messages.error(request, result["error"], extra_tags="danger")
        return result

    # Get or cache user
    user_cache_key = f"user_session_{user_id}_{request.session.session_key}"
    user = cache.get(user_cache_key)
    
    if not user:
        try:
            user = User.objects.get(id=user_id, is_active=True, is_staff=True)
            cache.set(user_cache_key, user, timeout=settings.CACHE_TIMEOUT)
            logger.debug(f"Cached staff user session for {user.email}.")
        except User.DoesNotExist:
            logout(request)
            logger.warning(f"Staff user {user_id} not found or inactive.")
            result["error"] = "Staff account not found or inactive."
            messages.error(request, result["error"], extra_tags="danger")
            return result

    # Staff profile validation
    staff_cache_key = f"staff_session_{staff_id}_{request.session.session_key}"
    staff = cache.get(staff_cache_key)
    
    if not staff:
        try:
            staff = StaffProfile.objects.get(id=staff_id, user=user, is_active=True)
            cache.set(staff_cache_key, staff, timeout=settings.CACHE_TIMEOUT)
            logger.debug(f"Cached staff profile for {user.email}.")
        except StaffProfile.DoesNotExist:
            logout(request)
            logger.warning(f"Staff profile {staff_id} not found for {user.email}.")
            result["error"] = "Staff profile not found."
            messages.error(request, result["error"], extra_tags="danger")
            return result

    # Role validation
    if staff.role != role:
        logout(request)
        logger.warning(f"Role mismatch for {user.email} (session:{role} vs profile:{staff.role}).")
        result["error"] = "Role authorization failed. Please log in again."
        messages.error(request, result["error"], extra_tags="danger")
        return result

    # Successful validation
    result.update({
        "user": user,
        "profile": staff,
        "role": staff.role
    })
    logger.debug(f"Validated staff session for {user.email} with role {staff.role}")
    return result
