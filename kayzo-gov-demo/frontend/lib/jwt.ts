// Simple JWT decoder (client-side only, no verification)
export function decodeJWT(token: string): any {
  try {
    const base64Url = token.split('.')[1];
    const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/');
    const jsonPayload = decodeURIComponent(
      atob(base64)
        .split('')
        .map((c) => '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2))
        .join('')
    );
    return JSON.parse(jsonPayload);
  } catch (e) {
    return null;
  }
}

export function getUserFromToken(token: string): { username: string; role: string } | null {
  const decoded = decodeJWT(token);
  if (decoded) {
    return {
      username: decoded.username || '',
      role: decoded.role || '',
    };
  }
  return null;
}

