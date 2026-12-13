---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-brief-sobre-s1
commit: dee9a66b6afa25e7eab267c1759be2202137a10e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049 (PR 1440, GERADOR-BRIEF-SOBRE-BRANCH S-1, E1.1836)

Gatilhos: `bin/forge-check` PROTEGIDO (classe C pelo `forge-check classe --head dee9a66b`), `bin/forge-testes` sensível; selo do brief.

Escopo lido: o delta `506a8c88..dee9a66b` em `bin/forge-check` (`SOBRE_DO_CABECALHO`, `ETAPAS_COM_SOBRE`, `reprova_do_sobre` e a chamada em `avaliar_brief`), a linha nova de `bin/forge-testes` e `tests/test_brief_sobre.py`, contra o modelo `docs/security/ameacas/gerador-brief-sobre-branch.md` (C8, A7, A8). Contagem por severidade: crítica 0, alta 0, média 0, baixa 0, informativa 3.

Afrouxa? Não. O S-1 só acrescenta uma reprovação ao selo (`bin/forge-check:10828`) e não muda nenhum caminho de aceite.

## Achados

## Sondas

## Detalhe dos achados
Mitigações conferidas no head:
- **C8, uma ocorrência na linha da `Branch:` (A8):** `bin/forge-check:11347`. Testes: `test_c8_duas_ocorrencias_reprovam` e `test_c8_sobre_fora_da_linha_da_branch_reprova`.
- **C8, forma por lista positiva antes de qualquer git:** `bin/forge-check:11349`, com `BRANCH_DO_ITEM` e depois o `check-ref-format --branch` (curto-circuito: o valor só chega ao git depois do `fullmatch`). Os refs seguintes vão com o prefixo `refs/remotes/origin/` e `--end-of-options` (`sha_do_commit`). Testes: CT-3 e `test_forma_reprova_pelo_ramo_da_forma`.
- **C8, etapa por lista positiva (A7):** `bin/forge-check:11353`. Etapa ausente, `ato-github` ou futura reprova. Teste: `test_c8_sobre_fora_da_etapa_codigo_reprova`.
- **Falha fechada:** sem `origin/<Sobre>` (`:11355`), sem `origin/<Base:>` (`:11357`) ou com P já na base (`:11359`), reprova. Só usa git de leitura, sem rede e sem `gh`.

Tentativas de furo (sonda local em repositório temporário, com o arranjo `Empilhado` do teste; todas reprovam e nenhum arquivo foi criado):
- Forma de shell: `$(touch${IFS}x)`, crase, `melhoria/$(touch x)`, `melhoria/p;touch x`, `--upload-pack=...`. Reprovam por "fora da forma"; o valor não chega ao git.
- `..` e afins: `melhoria/a..b`, `../melhoria/p`, `melhoria/../p`, `melhoria/p.lock`, `melhoria/p.`, `melhoria/p@{0}`. Reprovam por "fora da forma".
- Ref inexistente: `melhoria/fantasma` reprova por "sem refs/remotes/origin/".
- Campo vazio (`Sobre:` no fim da linha, ou seguido de outro campo) reprova, porque captura o vizinho e cai na forma.
- Caractere de controle no valor: o selo recusa o brief inteiro (rc=2) antes do S-1.
- `Base:` hostil (`--output=x`, `develop^{/p}`, `../develop`) com `Sobre:` válido reprova por "sem origin/<Base:>", sem efeito colateral.

Informativos (fora do bloco, sem caminho de ataque hoje):
- I1. Grafias variantes (`sobre:`, `SOBRE:`, dois-pontos de largura total, `Sobre :`) não são lidas como `Sobre:` e passam em silêncio. Hoje nada consome o campo, então não há como explorar. Para o S-5, a entrega deve ler o campo pela mesma `SOBRE_DO_CABECALHO` e reaproveitar `reprova_do_sobre` (é a C8 "também na entrega"). Dono: `tech-lead`, no PR do S-5.
- I2. `ETAPAS_COM_SOBRE = ("codigo",)` (`:11331`) é mais estrita que a C8, que aceita `ETAPAS_DE_CODIGO`. Do lado da segurança não afrouxa nada. Briefs de review, segurança e QA com `Sobre:` reprovam, e é preciso conferir se o S-5 conta com isso. Dono: `software-architect` (desenho).
- I3. A parte "na entrega" da C8 e os casos de abuso C4, C5, C2, C6, C7 e C9 seguem pendentes. São do S-2 ao S-5 e ficam fora deste corte.

Suíte: o CI do PR 1440 está verde no head `dee9a66b` (as 10 partes da suíte, a bateria e a instalação). Só a `catraca` falha, à espera de pareceres e rótulo. Rodei localmente `tests.test_brief_sobre`: 13 testes, OK.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas ausentes no PATH (lacuna, nada instalado): gitleaks, semgrep, osv-scanner, zizmor, actionlint. No lugar delas, grep do delta por padrões de segredo (nada encontrado) e leitura manual. O delta não toca dependência nem workflow.
