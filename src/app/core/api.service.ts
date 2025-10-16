
import { inject, Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { environment } from '../../environments/environment';
import { Observable } from 'rxjs';

@Injectable({ providedIn: 'root' })
export class ApiService {
  private http = inject(HttpClient);
  private base = environment.apiBase;

  login(email: string, password: string): Observable<any> {
    const body = { username: email, email, password };
    const headers = new HttpHeaders({ 'Content-Type': 'application/json' });
    return this.http.post(`${this.base}/login`, body, { headers });
  }

  getDashboard(): Observable<any> {
    return this.http.get(`${this.base}/header/dashboard`);
  }

  getCameras(): Observable<any[]> {
    return this.http.get<any[]>(`${this.base}/cameras`);
  }

  getProtectedData(): Observable<any> {
    const token = localStorage.getItem('token');
    const headers = new HttpHeaders({ Authorization: token ? `Bearer ${token}` : '' });
    return this.http.get(`${this.base}/protected`, { headers });
  }
}
