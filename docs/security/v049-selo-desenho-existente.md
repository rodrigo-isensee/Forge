---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-selo-desenho-existente
commit: e9e604612bc8d7ded65545d7682cc6e09c34b301
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-10
---
# Review de segurança: v049 (selo que reconhece desenho existente, E1.1326)

Gatilhos: controle do Forge (selo do `brief selar`), leitura de arquivos do disco fora da branch (cópia principal e `RAIZES_DE_BRIEF`).

Escopo lido: `git diff 6fd94d03...e9e60461` (`bin/forge-check` +65, `bin/forge-testes`, `tests/test_selo_desenho_existente.py`, mutantes, fragmento do changelog). O commit seguinte no remoto (71e3d5f7) só acrescenta o parecer de QA; o código revisado é o de e9e60461. CI do head e9e60461: run 48543457687 (CI), 48543458184 (Catraca) concluídos e verdes, e2e (`instalação`) incluso.

O que está certo: cada desenho é lido por `_ler_regular` (O_NOFOLLOW no último componente, S_ISREG pelo fd antes de ler, O_NONBLOCK, teto de 1 MiB), então FIFO, link no arquivo e `/dev/zero` não travam nem são lidos (provado por `test_fifo_na_pasta_de_desenho_nao_trava` e `test_t6_link_no_lugar_do_desenho_nao_e_lido`); teto de 400 arquivos por pasta com aviso; teto de 10 cartões; cartões tirados do pedido e filtrados pelo quadro, nunca do brief; tudo que se imprime passa por `sem_controle`/`caminho_impresso` (nenhuma linha de veredito forjada pelo nome do arquivo); exceção não tratada derruba o selo (falha fechada); o caminho do Entregar só entra num conjunto de exclusão, nunca é aberto (`..` no Entregar não abre nada). Nada no diff afrouxa controle de segurança: a premissa é nova e só reprova.

## Achados
- A1 (recomendado) bin/forge-check:10485 · a pasta de desenho que é link é seguida: `os.listdir` e o `os.open` passam pelo link de diretório (O_NOFOLLOW só vale no último componente), contra o "sem seguir link" da docstring. Corrigir: exigir que o realpath da pasta fique sob o realpath da base, como em 4405-4410.
- A2 (recomendado) bin/forge-check:10506 · `lidos` guarda o conteúdo de todos os desenhos de uma vez: até 2 pastas × 3 bases × 400 arquivos × 1 MiB (cerca de 2,4 GB) em memória. Corrigir: ler e testar um arquivo por vez (laço que não acumula) ou teto total de bytes com aviso.

## Sondas

## Detalhe dos achados
A1 · evidência: `bin/forge-check:10485` (listagem) e `:10506` (leitura). Sonda local: `docs/arquitetura` como link para uma pasta fora do repositório com `alvo.md` contendo um ID de cartão; `desenhos_existentes` devolveu `docs/arquitetura/alvo.md` e `_ler_regular` leu o conteúdo. Caminho de ataque: quem comete no projeto um link de pasta em `docs/arquitetura` faz o selo do Jarvis ler `*.md` de qualquer pasta legível pela conta dele; o ganho é pequeno (só um bit, "contém o ID", e o nome do arquivo aparecem na linha de reprovação), por isso não bloqueia. Severidade baixa. Correção mínima: em `desenhos_existentes`, pular a pasta cujo `os.path.realpath` não está sob `os.path.realpath(base)` (o mesmo padrão de `relative_to` de 4405-4410), com teste de link de pasta ao lado de `test_t6`. Esforço P. Dono: o autor do PR (dev do forge-check).

A2 · evidência: `bin/forge-check:10506` monta a lista inteira antes do laço dos IDs (`:10507-10510`). Caminho de ataque: quem comete centenas de desenhos grandes no projeto (ou em `~/.forge-contrib`) faz o `brief selar` crescer em memória até o limite da máquina; negação de serviço local do selo, sem ganho de dado. Severidade baixa. Correção mínima: inverter os laços (para cada arquivo lido, testar os até 10 IDs e descartar o texto) ou somar os bytes lidos e parar com aviso num teto total. Esforço P. Dono: o autor do PR.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff e sonda local com a biblioteca padrão; sem suíte nem mutação (o brief manda: a suíte é a do CI citado). Varredores de segredo e SAST não estão no PATH desta estação (lacuna registrada); o diff não traz credencial nem dependência nova.
