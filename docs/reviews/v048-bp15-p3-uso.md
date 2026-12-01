---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-bp15-p3-uso
commit: 9966198c6bc5ff9d9e48bfa733deb6582cb2a015
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (PR 1116, BP15 P3, eventos de uso no modelo; E14.1183)

Primeira rodada. Diff contra a `develop` (`e38e7371...9966198c`): 6 arquivos, +102/-7. Desenho: seção "Telemetria de uso (P3)" e linha P3 da tabela de corte de `docs/arquitetura/bp15-entrega-de-produto.md`.

- ci: 9966198c6bc5ff9d9e48bfa733deb6582cb2a015 verde

`gh pr checks 1116` no head 9966198c: suíte 1/10 a 10/10, bateria (passos, python 3.14, verificações longas, pareceres), instalação, catraca (conferência), teto de pulados e árvore já provada, todos `pass`; `bateria (espera parecer)` pendente, como esperado antes do parecer.

## Achados
- A1 (recomendado) tests/test_modelo_uso.py:13 · `TETO_SKILL = 1662` é um segundo teto de tamanho para a skill, que já tem o seu em `tests/fixtures/metricas-texto.json:227` (1665); dois números para o mesmo limite divergem na próxima edição. Basta o da fixture, ou ler o teto dela no teste.

## Parecer
Aprovado. O PR entrega o que a linha P3 pede, sem mais:
- `templates/projeto/docs/devops/uso.md`: os permitidos são os cinco do desenho mais `evento` (`uso`), todos só contagem (duração em faixa, dia sem hora); os proibidos trazem a lista inteira do desenho, com hash de identificador e o motivo, e "nem cifrado, nem truncado". "Onde fica" repete o desenho: log estruturado com `evento=uso`, consulta local agregada por dia, sem painel hospedado, retenção em ADR do projeto com o agregado diário como padrão. Mudar a lista pede parecer de segurança (LGPD), como o desenho manda.
- `praticas.md` do modelo: uma linha, decidida por leitura, com campo proibido como achado bloqueante; é a defesa do caso de abuso P3 listado no desenho.
- Changelog em fragmento; `CHANGELOG.md` intocado.

Skill `observabilidade-incidentes` reescrita para caber no teto (seção nova com 2 linhas, abaixo das 6 do desenho), julgada linha a linha contra a base:
- Logs: "identificador da requisição" virou "id da requisição"; os quatro campos e a proibição de senha, token, documento e corpo inteiro seguem.
- Métricas: os quatro sinais com os exemplos de saturação seguem; "Comece por" saiu, sem perda de dever (nenhuma outra linha limita a quatro). Alerta só para ação humana, com significado, impacto e primeiro passo, e a regra do ignorado duas vezes seguem. A verificação de saúde (`/saude`, usada pelo ambiente e pelo deploy) segue.
- Roteiro: os cinco passos intactos, com o ponteiro a `rollback.passos` do P1; "responsável" virou "dono".
- Fecho: vazamento e acesso indevido seguem ao `security-engineer`; ferramenta de monitoramento paga segue no `R-CUSTO`.
Nenhum dever saiu. A skill ficou em 1657 caracteres (base 1662).

`bin/forge-testes`: o diff troca uma linha só, a tupla `CONTEUDO`, que ganha `test_modelo_uso` (e o comentário cita E14.1159). `--listar` dos três arquivos tocados traz `test_modelo_uso`, `test_modelo_flags` e `test_skills_v0442`; nada saiu do mapa.

Testes: `tests/test_modelo_uso.py` cobre os critérios do desenho (as duas listas existem; proibidos com IP, e-mail, identificador de usuário, hash de identificador e corpo de requisição; nenhum proibido na lista de permitidos; a linha de leitura aponta para `uso.md`; a skill aponta para o modelo). A seção é lida até o próximo `## `, e a lista de proibidos afirma ao menos 5 itens (checklist 11). Rodei os afetados no head: `test_modelo_uso`, `test_skills_v0442`, `test_metricas_texto` e `test_modelo_flags`, 16 testes OK.

Guardas: nenhuma linha de guarda mudou (a única mudança de código é uma entrada de tupla), então não há mutante a declarar. Tamanho (H1): 1 linha de código, longe do teto. Neutralidade: lista genérica, sem nome de projeto nem provedor. Commit único, Conventional Commits em português.
