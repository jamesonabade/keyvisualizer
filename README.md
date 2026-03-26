# ⌨️ KeyVisualizer
Um visualizador de teclas leve e minimalista para Windows, desenvolvido em Python por Jameson Abade dos Santos. Ele exibe teclas e combinações (como CTRL + SHIFT + S) de forma sutil na tela, integrando-se nativamente à área de notificação da barra de tarefas para controle total.

## 📥 Download

Você não precisa compilar o código se quiser apenas usar o aplicativo!

**[Baixe a versão mais recente do KeyVisualizer.exe aqui](https://github.com/jamesonabade/keyvisualizer/releases/latest)**

*(Basta baixar o arquivo `.exe`, colocar em uma pasta da sua preferência e executar).*

## ✨ Funcionalidades
Exibição em Tempo Real: Mostra teclas como CTRL, SHIFT, ALT e WIN individualmente ou em combinação, com suporte a teclados padrão ABNT2.

Controle Total pela Tray (Bandeja do Sistema): Altere a aparência (Tamanho e Cor da Fonte, Cor de Fundo, Opacidade, Tempo de Exibição) diretamente clicando com o botão direito no ícone do aplicativo, sem precisar abrir arquivos de configuração.

Posicionamento Flexível: Escolha entre 4 posições na tela (Canto Inferior Direito, Centro Inferior, Canto Superior Esquerdo, Centro Superior).

Log de Teclas: Salva automaticamente as teclas digitadas nos últimos 5 minutos em um arquivo key_log.txt.

Leveza e Discrição: Consumo mínimo de recursos, ideal para rodar em segundo plano durante gravações de tela, tutoriais ou uso diário. Possui opção de ocultar a exibição na tela mantendo apenas o log.

🚀 Pré-requisitos
Você precisará do Python 3.11+ instalado. Instale as bibliotecas necessárias com o comando:

```Bash
pip install pynput pystray Pillow
```
(Nota: Bibliotecas como tkinter e winreg já são nativas do Python no Windows).

## 🛠️ Como gerar o Executável (.exe)
Para transformar o script em um arquivo executável único e sem janela de console, siga os passos:

Abra o terminal na pasta do projeto.

Execute o comando do PyInstaller:

```Bash
pyinstaller --noconsole --onefile --icon=icon.ico --add-data "icon.ico;." --name KeyVisualizer main.py
```
O arquivo final KeyVisualizer.exe será gerado dentro da pasta dist/.

Mova o KeyVisualizer.exe para a pasta raiz onde deseja mantê-lo (o arquivo settings.ini e o key_log.txt serão criados automaticamente ao lado dele na primeira execução).

## ⚙️ Configuração
O KeyVisualizer é Plug and Play. Na primeira execução, ele cria automaticamente um arquivo settings.ini com as configurações padrão.

Todas as configurações podem ser alteradas em tempo real clicando com o botão direito no ícone "K" azul na bandeja do sistema (perto do relógio do Windows) e navegando pelo menu Aparência ou Posição da Tela.

## 📝 Rotação e Armazenamento de Logs

O KeyVisualizer mantém um registro das teclas pressionadas em um arquivo local chamado `key_log.txt`. Para garantir que o arquivo não cresça indefinidamente e consuma espaço desnecessário, o sistema de logs funciona com uma **janela de tempo contínua de 5 minutos**.

**Como funciona:**
- A cada nova tecla pressionada ou solta, o sistema lê o arquivo de log atual.
- Registros que possuem uma data e hora (timestamp) mais antigos que 5 minutos em relação ao momento atual são automaticamente descartados.
- A nova ação é adicionada e o arquivo é salvo novamente.
- Isso garante que o `key_log.txt` contenha estritamente o histórico dos últimos 5 minutos de uso, mantendo o arquivo sempre leve.