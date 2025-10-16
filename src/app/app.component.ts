import { Component, OnInit, OnDestroy } from '@angular/core';

@Component({
  selector: 'app-root',
  standalone: false,
  templateUrl: './app.component.html',
  styleUrls: ['./app.component.css']
})
export class AppComponent implements OnInit, OnDestroy {
  // URL do stream RTSP
  rtspUrl = 'rtsp://cury:Cury2325@streamserver.sensoreng.com.br:6554/cury/camera01';
  
  // URL do snapshot (será atualizada periodicamente)
  snapshotUrl = '';
  
  // Intervalo de atualização
  private updateInterval: any;
  private updateIntervalMs = 10000; // Atualiza a cada 10 segundos

  // Dados da câmera selecionada
  selectedCamera = {
    name: 'Câmera MV/Planta I',
    model: 'S24892/2423MV90',
    status: 'ONLINE',
    location: 'Rio de Janeiro/RJ'
  };

  // Configurações do timelapse
  config = {
    cameraId: '10, 15, 20 min',
    weekDays: 'Segunda, Ter',
    timeRange: '8 as 18 / 8 as 24',
    startDate: '2025-10-02',
    startTime: '00:00',
    endDate: '2025-10-03',
    endTime: '00:00',
    timelapseStart: '2025-10-02',
    timelapseEnd: '2025-10-03',
    fps: 30
  };

  // Imagens do mosaico (simuladas)
  mosaicImages: string[] = Array(15).fill('https://picsum.photos/200/150?random=');

  // Câmeras disponíveis
  cameras = [
    'Câmera MV/Planta I',
    'Câmera MV/Planta II',
    'Câmera MV/Planta III'
  ];

  ngOnInit() {
    // Inicia a atualização do snapshot
    this.updateSnapshot();
    this.updateInterval = setInterval(() => {
      this.updateSnapshot();
    }, this.updateIntervalMs);
  }

  ngOnDestroy() {
    // Limpa o intervalo quando o componente é destruído
    if (this.updateInterval) {
      clearInterval(this.updateInterval);
    }
  }

  updateSnapshot() {
    // Gera URL do snapshot com timestamp para evitar cache
    const timestamp = new Date().getTime();
    
    // URL do servidor Python backend
    this.snapshotUrl = `http://localhost:3000/snapshot?t=${timestamp}`;
  }

  onCameraChange(event: Event) {
    const target = event.target as HTMLSelectElement;
    console.log('Câmera selecionada:', target.value);
  }

  onGenerateTimelapse() {
    console.log('Gerando timelapse...');
  }

  onDownloadTimelapse() {
    console.log('Baixando timelapse...');
  }

  onLoadComparison() {
    console.log('Carregando comparativo...');
  }

  onShareComparison() {
    console.log('Compartilhando comparativo...');
  }
}
