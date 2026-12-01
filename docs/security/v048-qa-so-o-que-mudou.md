---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-qa-so-o-que-mudou
commit: b322e11e3357f49b47e09cb49c4d7693d25e0158
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (#1087, QA olha só o que mudou), 1ª rodada completa (E14.964)

Diff lido: `8ed2ca2a..b322e11e` (merge-base com a develop), dois commits (`584b24bf`, `b322e11e`), quatro arquivos: `agents/qa-engineer.md`, `tests/config.json`, `tests/test_forge_mutante.py` e o fragmento `changelog.d/v048-qa-so-o-que-mudou.md`.

- ci: b322e11e3357f49b47e09cb49c4d7693d25e0158 verde

Lido em `gh pr checks 1087`: as cinco partes da suíte, `bateria (python 3.14)`, `pareceres`, `passos`, `verificações longas`, `instalação`, `teto de pulados`, `árvore já provada` e a `catraca` verdes no run 46578863822 do head; só `bateria (espera parecer)` aguarda os pareceres. Rodado aqui, só o tocado: `tests.test_forge_mutante.TextoQueMandaUsarAFerramenta` (3 testes, OK).

Gatilhos: texto de agente que define portão de QA (R-QA), invariante em `tests/config.json`, âncora de teste estrutural.

## Limitar o QA ao diff abre caminho para quebra fora dele?
Não. A quebra fora do diff é pega pela suíte inteira, que continua obrigatória no CI do PR para o merge (`docs/regras/R-QA.md:12`; `agents/qa-engineer.md:15`, intacto no conteúdo: o QA cita o check-run `bateria` do mesmo sha). O texto novo (`agents/qa-engineer.md:20`) restringe o que o QA testa à mão, não o que o CI roda; e ainda manda rodar os testes de regra que o diff alcança, além do diff. Seguem de pé, sem mudança de sentido: cada `CA-n` vira teste (linha 13), vermelho antes do verde e mutação no diff (linha 17), `forge-mutante` com um mutante por linha de guarda mudada (linha 21), e a revalidação pelo `forge-check parecer delta`. A 1ª rodada continua listando tudo.

## O que aperta, o que é neutro e o que afrouxa
- **Aperta:** a regra nova de escopo vira invariante (`tests/config.json:578`) e ganha `porque` ligado a R-QA (`tests/config.json:974`); antes a frase equivalente ("a 1.ª rodada lista tudo") não estava protegida.
- **Neutro:** a frase removida "Local, rode seus cenários." continua valendo pela fonte (`docs/regras/R-QA.md:12`), e o "vermelho antes do verde" exige rodar o teste novo. "envie pronto" virou "envie": o freio de custo (comando local verde antes do push, rerun com motivo) ficou. A descrição e os passos 1 e 5 só mudaram de redação. A âncora nova do teste (`tests/test_forge_mutante.py:870`, linha que começa com `5. `) casa uma única linha do agente (`agents/qa-engineer.md:22`); se sumir, o `next` lança e o teste cai; se outro `5. ` aparecer antes, a igualdade com a linha do `forge-mutante` falha. Não há como o teste passar em silêncio.
- **Afrouxa:** nada de verificação. Nenhum invariante, `porque`, asserção ou job foi removido; o diff só acrescenta ao `tests/config.json`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas usadas: leitura do diff, o teste do módulo tocado e o estado dos checks pela API do GitHub. Faltam no ambiente gitleaks, semgrep, zizmor, actionlint e osv-scanner (lacuna); o diff não traz workflow, dependência nem segredo.
