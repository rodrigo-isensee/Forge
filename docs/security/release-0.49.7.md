---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.49.7
branch: melhoria/v049-release-0497b
commit: 9b6240bee3c8fde651a97ab312e9874dd2ce6391
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: release-0.49.7 (E2.4)

Leva inteira contra a main: `origin/main..9b6240be` (os 20 itens da 0.49.7 e a marca, PR 1425), num parecer só. Cada item já tem o seu parecer de segurança aprovado em `docs/security/v049-*.md`; aqui a pergunta é se a soma deles abre caminho que nenhum item sozinho abria.

Gatilhos: hooks (hooks/segundo_plano.py), controle de portão (bin/forge-check, bin/forge_pareceres.py, bin/forge-fechar, tests/catraca.py), script do atalho (scripts/jarvis), leitura de anotação do CI (scripts/pesos-do-ci.py), afrouxamentos rotulados (PRs 1397, 1401, 1412).

## Escopo lido
Código fora de `tests/` e `docs/`: bin/forge-check, bin/forge-fechar, bin/forge-mutante, bin/forge-ritmo, bin/forge-testes, bin/forge_check_brief_cache.py, bin/forge_disparados.py, bin/forge_estado.py, bin/forge_pareceres.py, bin/forge_tamanho.py, hooks/segundo_plano.py, scripts/jarvis, scripts/pesos-do-ci.py, tests/catraca.py, tests/config.json, agents/jarvis.md, agents/agile-coach.md e as duas skills tocadas. Nada em `.github/` nem `.githooks/` mudou na leva.

## Visão da leva (interações entre itens)
- **Publicar com head descendente (PR 1412) × lista fechada (G2 R10, PR 1403):** `aceito_no_publicar` (bin/forge-check:3977) só aceita head diferente do `commit:` quando todo commit do intervalo é só de parecer na raiz de uma pasta de parecer (`fora_de_parecer`, bin/forge-check:3952; aceites e subpastas fora); o `aceito` só é chamado depois de o PR aberto ser único e com `headRefName` igual à branch (bin/forge_pareceres.py:150), então o `branch:` que chega ao `git fetch` do `git_lido` já é um nome de branch existente no GitHub (não começa por `-`). O caminho da lista fechada sai de `LISTA_FECHADA` lido pela árvore sintática, sem executar o módulo (bin/forge-fechar:2493), e o arquivo da lista entrou em `PROTEGIDOS` (tests/catraca.py:51), ao lado de bin/forge_pareceres.py, que já estava: mudar a constante ou a lista cai na catraca. As duas mudanças se fecham uma à outra.
- **Motivo da catraca no promover (PR 1418):** o stderr vira uma linha sem caractere de controle e com no máximo 300 caracteres (bin/forge-fechar:1818-1819); a recusa continua sem promover nada.
- **Hook segundo_plano (PR 1402):** fora do `hooks/hooks.json` (0 ocorrências), sem efeito na sessão até o P1d. Lê só o transcript do próprio agente, pelas duas formas de caminho, com `O_NOFOLLOW`, arquivo regular, teto de 16 MiB e prazo; falha aberta registrada no erros.log, decisão já tomada no parecer do item.
- **Atalho com laço supervisor (PR 1416):** reabre só com os mesmos argumentos que o dono passou, só dentro do tmux, até 3 vezes em 30 min; o log de quedas não grava saída do claude e limpa espaço e controle do nome do projeto; a espera de teste só aceita inteiro (scripts/jarvis:116).
- **Uso da conta no `forge ritmo` (PR 1424):** só disco local, sem rede (`R-CUSTO`), soma só contadores de tokens das sessões do próprio usuário; link na pasta ou no arquivo não é seguido. Sem fronteira de confiança atravessada.
- **Pesos do CI (PR 1419):** o mapeamento pelo último nome só vale com um dono único no plano e continua atrás do filtro da execução (anotação de PR ou fork não entra).
- **Briefs prontos e disparados (PRs 1398, 1407, 1408):** módulos sem chamador nesta leva; gravação 0600 e atômica pelo caminho já revisado do `gravar_privado`.
- **forge-mutante:** o semáforo passa a rodar com o cwd na pasta da rodada, mas o script continua vindo do plugin (`raiz`), com `-s -E`; o cwd não entra no caminho de importação de um script.
- **Afrouxamentos (1397, 1401, 1412):** os três têm o aceite do dono no pedido v049 (12/12 21:47 e 11/12 12:30) e o parecer de segurança do item; somados, nenhum toca a mesma guarda que outro afrouxou.

## Segredos
Linhas acrescidas da leva varridas pelas formas de chave de forja, de nuvem e de chave privada: só aparecem padrões de regex e montagens de teste por concatenação (corpus de detecção), nenhum valor real. A varredura com a ferramenta de segredos fica para o passo Segredo do CI.

## Provas e suíte
Sem PR para esta branch: a suíte inteira fica para o CI do PR (E3.1). O CI de push da develop no 9b6240be estava `queued` na hora deste parecer, então a linha `ci:` não é gravada. Referência do autor: o PR 1425 (head 52ccc207, junção 9b6240be) com catraca, bateria e as 10 partes da suíte em `success`. Rodei os testes que tiravam dúvida da leva: `python3 -m unittest tests.test_publicar_ancestral tests.test_hook_segundo_plano tests.test_ritmo tests.test_fechar_promover_dryrun tests.test_selo_confere_cobre`, 118 testes, OK. `shellcheck -x scripts/jarvis bin/forge-fechar`: sem aviso.

## Riscos aceitos e ferramentas
Nenhum risco aceito novo nesta leva além dos três afrouxamentos já aceitos pelo dono. Ferramentas: shellcheck (local). Faltaram no ambiente, lacuna registrada: a ferramenta de segredos, a de dependências, o SAST, as duas de workflow e a de imagem/IaC; cobertas pelo CI do projeto.
