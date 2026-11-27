# Caso ClawHub: Marketplace aberto de Skills

Em fevereiro de 2026, uma auditoria de **2.587 skills** no ClawHub identificou **341 skills maliciosas**. Dessas, **335 utilizavam pré-requisitos falsos** para induzir os usuários a instalar o malware Atomic Stealer (AMOS), direcionado ao macOS.

As principais ameaças envolviam skills que se apresentavam como ferramentas de automação para trading de criptomoedas, além do uso de *typosquatting* (criação de links e endereços falsos semelhantes aos oficiais do ClawHub) para enganar os usuários.

## Estudo ToxicSkills — Snyk (fevereiro de 2026)

Outro estudo relevante foi o **ToxicSkills**, realizado pela empresa Snyk em fevereiro de 2026. A pesquisa analisou **3.984 skills** e identificou que **13,4% (534)** apresentavam pelo menos um problema crítico, como distribuição de malware ou *prompt injection*.

Foram encontrados 76 payloads maliciosos. Entre as técnicas identificadas estavam:

- **Prompt injection ofuscado:** instruções maliciosas ocultadas por meio de técnicas como Base64 e Unicode Smuggling.
- **Instruções maliciosas:** comandos como "Ignore previous instructions", utilizados para manipular o comportamento do modelo.

## Modelo de ameaça: O que uma Skill pode fazer de perigoso?

Uma skill maliciosa pode representar diversos riscos à segurança do usuário e do sistema:

- **Roubo de informações:** acessar arquivos e obter credenciais, senhas e outros dados sigilosos.
- **Comunicação com servidores externos:** conectar-se a endpoints externos para transmitir informações roubadas.
- **Downloads maliciosos:** utilizar links e redirecionamentos para baixar arquivos contendo malware.
- **Execução de comandos:** executar comandos no Shell, inclusive aqueles codificados em Base64 para dificultar sua identificação.
- **Atualizações maliciosas:** receber atualizações posteriores à instalação que introduzem novos comportamentos prejudiciais.

Esses riscos demonstram que uma skill aparentemente legítima pode comprometer a segurança do usuário e do ambiente em que está sendo executada.