---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-ux-desenho-dono
commit: 80365f2a0751653032b2d5ae8619934940151390
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (#1073, DESENHO-DO-DONO-FONTE-DA-TELA, E14.834, 1ª rodada, E14.861)

1ª rodada, diff `e83f6403..80365f2a` (1 commit, 4 arquivos: `skills/ux-design/desenho-do-dono.md` novo, `skills/ux-design/SKILL.md` com 1 linha trocada, `tests/test_orcamento_instrucao.py` +25, fragmento `changelog.d/v048-ux-desenho-dono.md`). Os commits de parecer seguintes (07e1334e, bcdb7b59) não tocam `skills/`, `tests/` nem `changelog.d/`.

## Gatilhos
Gatilhos: nenhum (texto de skill e teste estrutural; nada em `hooks/`, `docs/regras/`, `tests/catraca.py`, `tests/config.json`, `.github/`, dependência, segredo ou configuração).

## Conferido
- O texto novo não dá ao agente permissão, comando nem caminho de escrita fora de `docs/ux/<demanda>/`; não afrouxa portão: a divergência do desenho vira pergunta ao usuário (`R-DECISAO`) e a comparação ausente bloqueia a parte de tela.
- O ponteiro usa `${CLAUDE_PLUGIN_ROOT}` para um arquivo do próprio plugin; sem leitura de caminho vindo de entrada.
- O teste novo (`DesenhoDoDono`) só lê arquivos do repositório com a biblioteca padrão; sem rede, subprocesso nem escrita.
- Teste afetado rodado na cópia: `python3 -I -m unittest discover -s tests -p test_orcamento_instrucao.py`, Ran 11 tests, OK.
- ci: 80365f2a0751653032b2d5ae8619934940151390 verde

## Achados
- A1 (recomendado) skills/ux-design/desenho-do-dono.md:6 · "O desenho entra como veio" manda versionar o anexo do usuário sem filtro; captura de sistema em uso pode trazer dado pessoal real ou credencial à vista. Correção: "como veio, com dado pessoal ou segredo trocado por fictício (na dúvida, pergunta ao usuário)".

## Sondas

## Detalhe dos achados
A1. Evidência: `skills/ux-design/desenho-do-dono.md:6` ("entra em `docs/ux/<demanda>/desenho-do-dono/` como veio"). Caminho: o usuário entrega como "desenho" uma captura de tela do sistema atual (caso comum); o `ux-designer` a grava sem tratamento e ela entra no histórico do git do projeto, alcançando todos com acesso ao repositório (e o público, se ele for aberto), sem como apagar de fato depois. A própria skill já pede "amostra anonimizada" em `skills/ux-design/SKILL.md:13`; a regra nova não segue o mesmo cuidado. Severidade: baixa (depende do conteúdo do anexo; sem atacante ativo, é exposição por descuido, LGPD). Correção mínima: a cláusula acima no item 2. Esforço: P. Dono: autor da branch (texto da skill `ux-design`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do diff e o teste afetado; o detector de segredos não está no PATH (lacuna registrada; o diff é só texto sem credencial, conferido à mão).
