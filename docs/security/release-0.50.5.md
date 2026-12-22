---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.50.5
branch: melhoria/release-0.50.5
commit: 8e91fd51e247d6f048ca93662f72fda4f8cc83d9
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-22
---
# Review de segurança: release-0.50.5 (E2.4, a leva inteira contra a main)

Lido: `origin/main` (3d635469) até 8e91fd51, os 29 PRs e a marca. Li inteiro o diff de `bin/`, `hooks/`, `scripts/`, `.github/`, `migrations/` e `stacks/`. Cada PR já tem parecer próprio; aqui se julga o conjunto. Nenhum bloqueante e três recomendados.

Gatilhos: CI/CD (`.github/workflows/release.yml`), controles do Forge (`hooks/`, `bin/forge-check`), segredos e configuração (sandbox do projeto, migração 0.50.5), execução fora do sandbox nos atalhos.

- ci: 8e91fd51e247d6f048ca93662f72fda4f8cc83d9 verde

No Revisar-sha (run 51183955330), suíte (10 partes), instalação, mutação e catraca passaram; só a `bateria` esperava os pareceres. Depois dele, a branch só recebeu commit de parecer.

## Achados
- A1 (recomendado) templates/projeto/.claude/settings.json:38 · fora do delta (G1.2): o modelo segue sem as duas entradas do denyWrite. O projeto criado na 0.50.5, ou que ligar o sandbox nela, não roda a migração 0.50.5: segue sem a proteção mesmo depois do patch. Aplicar o patch antes, ou migrar de novo na próxima
- A2 (recomendado) bin/forge-changelog:40 · não explorável: ninguém decide pela marca ainda. A lista de caminhos de guarda não tem scripts/, .githooks/, migrations/, stacks/, templates/projeto/.githooks/ nem tests/catraca.py; release que só mexe neles sairia como sem guarda. Completar antes do PR-1e2
- A3 (recomendado) hooks/doutor.py:376 · não explorável: o registro abertura ainda não tem leitor. É o A2 aberto do parecer do 1640: com a trava presa, o SessionStart estoura o prazo e o registro velho fica no disco. Apagar o registro antes de pedir a trava, antes do PR-1e2

## Sondas

## Afrouxamento
Afrouxamento real: não

| PR | O que muda na regra | Afrouxa? |
|---|---|---|
| 1635 | O `pr` passa a conferir no estrito todo documento do diff. Só o pré-voo (`--previo`) troca por aviso o parecer conferido que o git não lê; `pr`, CI e merge seguem reprovando | não |
| 1641 | A VD-3 procura a prova onde o doutor a grava; tirar o marcador do projeto não a dispensa mais | não, aperta |
| 1650 | Só custo: leituras guardadas durante uma decisão e um filtro antes do laço das regras | não |
| 1652 | A release cria a marca sem guarda só com as quatro condições; marca que já existia deixa o job vermelho | não |
| 1659 | Cache de outra versão do plugin passa de silêncio a aviso | não, aperta |
| 1661 | Leitura estrita da sessão em curso, sem chamador; a trava de versão não muda | não |

Os outros 23 não tiram guarda. Na leva, `docs/regras/`, `tests/config.json`, `tests/catraca.py`, `hooks/conformidade.json`, `.githooks/`, `templates/`, `agents/`, `skills/` e `docs/security/aceites/` não mudam.

## O conjunto
- **Tolerância da versão nova (1631, 1640, 1641, 1646, 1651, 1652, 1656, 1657, 1659, 1661):** as peças entram sem efeito. `prova_de_sessao_em_curso` (`bin/forge-check:13739`) não tem chamador, e o `patch_sem_guarda` do cache só é lido por ela. Ela exige as duas entradas no `denyWrite`, então o projeto do A1 falha fechado: não ganha a tolerância.
- **Atualização da 0.50.4 para a 0.50.5:** o cache deixado pela 0.50.4 vira aviso de versão não conferida, sem travar. O `{}` que o doutor cria vale como ausente. O registro `autores` antigo, sem `briefs`, segue aceito pelo hook `agentes` e pela `forge-copia`. A migração só acrescenta, recusa link e troca o arquivo de uma vez.
- **Filtro do hook `conformidade` (1650):** comparei `caminho_barrado` com o filtro e com o laço inteiro, para as 63 regras e 9 papéis, num projeto e no Forge: 38.826 casos, 12.286 recusas, nenhuma divergência.
- **Promoção da espera (`deps --selar`; 1639, 1653, 1658, 1664, 1665):** a criação automática está desligada no código (`ESPERA_AUTOMATICA`, `bin/forge-copia`), sem variável que a religue, e nenhum atalho ou hook chama o `--selar`. À mão, ele recusa dentro do sandbox, confere por descritor sem seguir link e grava a âncora com a lista que conferiu. O conteúdo da espera ainda é o que a cópia instalou; essa confiança é a da decisão do dono de 14/12 (COPIA-LEVE-DISCO, D2).
- **Laço dos atalhos com a retomada (1642, 1645, 1647):** a passada de fundo roda fora do sandbox, só com a ferramenta do plugin. Ela exige que a versão segure a cópia do autor retomável e que o hook recuse a retomada sem cópia; as duas guardas estão na leva, então não há janela com só uma.
- **Release (1646, 1652):** a versão é validada antes de virar ref, não há interpolação de contexto no passo e as permissões não mudam. As notas da 0.50.5 não abrem com `Guarda: não`, então esta versão não ganha a marca.

## Detalhe dos achados
**A1.** Severidade baixa, esforço P, dono `tech-lead` (o patch, só o dono do Forge aplica).
- Evidência: `migracoes_pendentes("0.50.5", "0.50.6")` devolve lista vazia; `bin/forge-init:256` grava a versão do plugin no projeto novo; `ligar_sandbox` (`bin/forge-upgrade:110`) usa o `denyWrite` do mesmo modelo.
- Caminho de ataque: um agente desviado, dentro do sandbox do projeto, grava `{}` em `.forge/run/versao-nova`. A VD-3 deixa de ver o atraso, e o projeto segue com guardas de uma versão velha.
- Correção mínima: aplicar `docs/engineering/v049-trecho-deny-write.patch` antes da promoção. Se a versão sair sem ele, a próxima leva o patch e também repete o passo da migração 0.50.5, que é idempotente. Só o patch não alcança os projetos criados no intervalo.
- **A condição de release:** o parecer do 1657 punha o patch como condição da 0.50.5. Ela foi retirada por decisão técnica do time, com o motivo de que o projeto novo fica como na 0.50.4. O motivo vale para hoje, mas não diz que esse projeto fica fora da migração. Reavaliei e não bloqueio: nenhum projeto fica pior que na main, a tolerância que dependeria das entradas falha fechada e a perda se desfaz com outra migração. Isto não é aceite de risco. O PR homolog → main deve dizer a consequência inteira, para o dono decidir se aplica o patch antes.

**A2.** Severidade baixa, esforço P, dono `tech-lead`.
- Evidência: `sem-guarda-cabe` no commit ad59071b, que muda `scripts/jarvis-forge` (código que roda fora do sandbox), dá rc 0, ou seja, "cabe". O resíduo do ADR 0021 só cita `agents/`, `skills/` e `docs/`.
- Efeito futuro: com o leitor ligado, uma correção de segurança nesses caminhos poderia chegar como se não endurecesse nada, e a sessão em curso não travaria.
- Correção mínima: somar à lista `scripts/`, `.githooks/`, `migrations/`, `stacks/`, `templates/projeto/.githooks/` e `tests/catraca.py`, com teste, antes do PR-1e2.

**A3.** Severidade baixa, esforço P, dono `tech-lead`. Evidência: `gravar_abertura` (`hooks/doutor.py:376`) segue pedindo a trava antes de tirar o registro velho; a sonda está no parecer do 1640. Naquele PR sozinho parecia só um registro sem uso; com o leitor do 1661 na mesma leva, vira prova velha que ele aceitaria por até 2 dias assim que tiver chamador. Correção mínima e teste: os daquele parecer.

O A1 do parecer do 1635 (`bin/forge-check:528`, parecer com espaço antes do frontmatter) também foi mesclado aberto; o `docs --base` da leva o pega. Os outros recomendados seguem nos pareceres dos itens.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodei só o que tirava dúvida: `test_migracao_0_50_5`, `test_vd3_sem_marca`, `test_agentes_copia_some`, `test_versoes_marca_sem_guarda` e `test_forge_check_sessao_em_curso` (150 testes, OK), mais o diferencial do filtro e as sondas do A1 e do A2. A suíte inteira fica com o CI. Busca por forma de chave e de token em todos os commits da leva: nada. Faltam no PATH as ferramentas de segredos, de dependências, de SAST e de workflow; é lacuna.
