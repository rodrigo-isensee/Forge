# Uso do produto — {{PROJETO}}

Propósito: dizer que eventos de uso o sistema pode registrar e quais campos ficam fora, para saber o que é usado sem guardar dado de pessoa. Público: o dono do projeto, o `devops-engineer` e quem revisa o código. Revisão: 2026-12-01.

O review lê esta lista (`docs/engineering/praticas.md`, linha "Evento de uso"): evento com campo fora dos permitidos é achado bloqueante. Mudar a lista pede parecer de segurança (LGPD, skill `cyber-security`).

## Campos permitidos
Só contagem, nunca conteúdo:
- `evento`: sempre `uso`.
- `funcao`: nome da função ou da tela usada.
- `resultado`: `ok` ou `erro`.
- `duracao`: em faixa (por exemplo, `<1s`, `1-5s`, `>5s`), nunca o valor exato.
- `versao`: versão da aplicação.
- `dia`: a data, sem hora.

## Campos proibidos
Nenhum destes entra no evento, nem cifrado, nem truncado:
- nome, e-mail, telefone, documento, endereço;
- IP;
- identificador de usuário, de sessão ou de dispositivo;
- hash de identificador (com poucas entradas possíveis, o hash se reverte);
- corpo de requisição e texto digitado;
- localização precisa e user agent completo;
- segredo, senha ou token.

## Onde fica
- No log estruturado que já existe (skill `observabilidade-incidentes`), com `evento=uso`.
- A leitura é por consulta local, agregada por dia, sem painel nem serviço hospedado (custo e dado de usuário em terceiro), salvo ADR do projeto.
- A retenção do evento bruto é decidida em ADR do projeto; o padrão sugerido é guardar só o agregado diário.
