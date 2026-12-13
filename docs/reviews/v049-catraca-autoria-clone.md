---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-autoria-clone
commit: bed8a7b02f3215d64c7d1ac7e7d5809bc7333c0a
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-12
---
# Review: v049 (PR 1417, PR-3b, rodada 3, E1.1691)

- ci: bed8a7b02f3215d64c7d1ac7e7d5809bc7333c0a verde

## Escopo da rodada
Esta rodada é uma revalidação (H3, R-REVIEW). Li só o `forge-check parecer delta` deste arquivo, no intervalo
a9f479af..bed8a7b0, dentro do domínio "código e testes": `bin/forge-check`, `tests/test_autoria_clone.py` e as specs
`tests/mutantes/v049-e1819-3b-{2,3,6,7,8}.json`. O delta é a volta 3 (E1.1679): o publicar decide que o clone é o Forge
pelo `origin`, e não mais pelo manifesto, pelo HEAD ou pelo `.forge/versao`. Ela responde ao A1 (N11) e ao A2 (N8) da
segurança no a9f479af. O head do PR 1417 é bed8a7b0, conferido com `gh pr view 1417 --json headRefOid`.

## Delta lido
- `bin/forge-check:1550-1565`: `origin_do_forge` lê o repositório do `origin` do clone com `git_lido`, a mesma leitura
  que o publicar usa para achar o PR. Depois procura o mesmo repositório num `*/.git/config` da área do Forge, com o
  leitor estrito `origin_do_disco` do hook. Quando o `origin` do clone ou o da área não é legível, o resultado é None.
  None igual a None dá True, ou seja, o clone conta como Forge e é recusado: esse lado é o seguro.
- `bin/forge-check:1575`: o ramo do Forge em `autorias_do_publicar` passa a aceitar `origin_do_forge(real)` ou o
  manifesto da principal. Isso fecha o S1 da segurança: o Forge fora da área com `.forge/versao` próprio sai sem
  registros.
- `bin/forge-check:1547`: em `clone_da_area`, o `.forge/wt` com `versao` ao lado vale só se o `origin` do clone não está
  na área. Isso fecha o S2 (HEAD órfão, sem manifesto), que agora é subTest de T1 e linha da tabela de paridade.
- Testes: os projetos dos testes passaram para o `origin` próprio (`OUTRO`). Era necessário: com o `origin` do Forge,
  o projeto viraria Forge. T2 ganhou o `origin` de projeto, e com isso o 3B-M28 volta a morrer.
- Specs: 3B-M14, M23, M25 e M48 foram realinhados ao texto novo. 3B-M55 a M58 e M60 cobrem um operando cada das guardas
  novas. M49 e M50 saem junto com `manifesto_do_forge`. A paridade com o hook continua divergindo só para o lado seguro:
  o hook ainda decide pelo manifesto e grava, e o publicar recusa (R-DECISAO).

## D-4 (o afrouxamento não passa do aprovado)
A DECISÃO DO DONO de 2026-12-12 21:47 afrouxa a ADR 0019 só para as cópias da área liberada do mesmo repositório. O
delta faz o "é o Forge" depender de existir, na área do Forge, um clone com o mesmo `origin`. Quando a área não tem esse
clone, o resultado é "não é o Forge". Pode acontecer numa máquina nova, depois do `forge-copia varrer --apagar`, ou com
os `.git/config` da área editados (a pasta é gravável no sandbox). Nesse caso, um clone do Forge num `<x>/.forge/wt/c`
de uma pasta qualquer com `<x>/.forge/versao` volta a ser tratado como clone de projeto. O publicar então aceita o
registro de `<x>/.forge/run`, que o próprio agente escreve à mão (passo do S3 da segurança que o hook deixa passar).
A sonda S1 abaixo mostra isso: o bed8a7b0 publica, e o a9f479af recusava o mesmo caso pelo manifesto. A cópia não está
na área liberada do Forge, e o repositório dela não é o do projeto dono do `.forge/wt`. Isso fica fora da D-4 e regride
o N8 fechado na volta 1. A sugestão é comparar com uma âncora fixa do Forge, como o `origin` do repositório da sessão
ou do plugin, e recusar quando ela não for legível, em vez de usar a lista de clones que existem na área. Exigir só que
o `origin` do clone seja igual ao de `<x>` não basta: quem cria `<x>` também escolhe o `origin` dele.

## Teto (H1)
A ferramenta mede 163 linhas de código (`git diff --numstat --no-renames c47babc8...bed8a7b0`): `hooks/conformidade.py`
94, `bin/forge-check` 65 e `bin/forge-testes` 4. Rejulguei o corte sugerido, com o PR 1 em `hooks/conformidade.py` e
`bin/forge-testes` e o PR 2 em `bin/forge-check`, contra `tests.test_autoria_clone`:
- PR 1 sozinho (hook do head com o `bin/forge-check` da develop): todos os testes de escrita do hook passam, e caem
  15 falhas e 12 erros, todos do publicar e da paridade, que iriam no PR 2. Pela suíte, o PR 1 ficaria verde. Só que
  `test_publicar_principal_do_projeto_ignora_registro_de_clone` cai: entre os dois merges, a `develop` teria o hook
  gravando registros de clone em `<projeto>/.forge/run` e o publicar da develop lendo esse arquivo sem a `raiz`. A cópia
  principal aceitaria um texto escrito no clone (N7). O corte só fecha abrindo um afrouxamento na develop.
- Ordem inversa (forge-check do head com o hook da develop): o publicar quebra no import de `origin_do_disco`, que é
  novo no hook (20 erros e 16 falhas em 30).

O excesso se sustenta neste head. O motivo escrito na linha `teto:` do PR, porém, é circular: os testes iriam junto com
cada metade. O motivo que decide é o N7 no estado intermediário e a dependência do import. A correção do A1 soma linhas,
então o teto volta a ser julgado no delta da volta 4, com a linha `teto:` reescrita por esse motivo.

## Verificadores
- CI do head: os runs 49035304129 e 49035350840 estão em bed8a7b0 e concluídos com sucesso: as 10 partes da suíte, as
  baterias, a instalação e `catraca (conferência)`. Só `bateria` espera o parecer e só `catraca` espera o rótulo do dono.
  Não rerrodei a suíte inteira.
- Suíte do item no bed8a7b0: `python3 -m unittest tests.test_autoria_clone`, 30 testes OK.
- Mutantes: no corpo do PR, o autor declara os 10 novos ou realinhados, mortos um a um, e `--cobertura --base c47babc8`
  com rc 0. Não os refiz. O A1 é um caso que nenhum teste cobre, não um mutante vivo.

## Achados
- A1 (bloqueante) bin/forge-check:1565 · `origin_do_forge` só reconhece o Forge se um clone da área tiver o mesmo origin; sem esse clone (área vazia, varrida ou config editada), o Forge num `<x>/.forge/wt/c` com `<x>/.forge/versao` e registro à mão publica (S1). Passa da D-4; o a9f479af recusava. Âncora fixa que falhe fechado.

## Sondas
- S1 · AutoriaDeClone: clone_de(z/.forge/wt/c), z/.forge/versao, registro_em(z/.forge/run, linha com raiz), origin de self.repo trocado para OUTRO, publicar(clone) · espera: rc 1, autoria: sem registro (como no a9f479af) · obtido: rc 0, 4 POST, parecer publicado

## Parecer
Reprovado no bed8a7b0. O delta fecha o S1 e o S2 da segurança nos casos que os testes cobrem, sem afrouxar recusa
quando a área tem um clone do Forge. A decisão, porém, ficou presa a um estado mutável da máquina, a lista de clones
da área, e falha aberta quando essa lista não tem o Forge. Isso passa da D-4 (A1, sonda S1). Na volta: a decisão por
uma âncora fixa do Forge que falhe fechado, a S1 como subTest de T1, um mutante
por operando novo e a linha `teto:` com o motivo real. O fechamento do N8 e do N11 cabe à segurança (R-SEGURANCA); cito
o parecer dela sem refazê-lo.
