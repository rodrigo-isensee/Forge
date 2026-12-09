---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-release-abre-pedido
commit: c0f408991c7f488cb036ca6ca2f4475c347b7ec9
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-09
---
# Review: v049 (E1.1144, PR 1357, RELEASE-ABRE-PEDIDO-PELA-FERRAMENTA fatia 1)

Base 9d7aca27, head c0f40899; cópia própria por `forge-copia clone ... --revisao`.

- ci: c0f408991c7f488cb036ca6ca2f4475c347b7ec9 verde (`gh pr checks 1357`: as 10 partes da suíte, bateria, instalação e catraca (conferência) em pass; só `bateria (espera parecer)` pendente, que espera este parecer)

## Achados
- A1 (bloqueante) scripts/abrir-pedido-release.py:16 · VERSAO usa `\d` sem re.ASCII: `--versao ٠.٤٩.٥` (dígitos arábico-índicos) sai 0 e grava release-٠.٤٩.٥.md; a guarda da forma X.Y.Z deixa passar. Troque por `[0-9]` (ou re.ASCII, também em RELEASE) e ponha o caso no subTest do ataque 3.
- A2 (recomendado) scripts/abrir-pedido-release.py:74 · o maior release-*.md ilegível (link pendente, pasta homônima) derruba o script com traceback e rc 1, o código de "já existe"; capture OSError e saia 2 (Recusa).
- A3 (recomendado) scripts/abrir-pedido-release.py:70 · na troca de minor (0.50.0) o `Depende de:` herdado do maior release-*.md é o pedido da versão anterior (v049); vale dizer no uso que --depende-de é obrigatório na virada.

## Sondas
- S1 · `abrir-pedido-release.py --versao ٠.٤٩.٥ --pedidos <fixture com release-0.49.4.md>` · espera: rc=2, nada gravado · obtido: rc=0, gravado release-٠.٤٩.٥.md

## Parecer
Reprovado por A1: a guarda declarada da forma X.Y.Z (rc 2) falha aberta com dígitos Unicode e grava o pedido com rc 0 (S1, sonda em fixture no scratchpad, `python3 -I`). A correção é de uma linha; o mutante da guarda da versão (scripts/abrir-pedido-release.py:84, fullmatch) segue valendo e o caso novo entra no ataque 3.

O resto confere:
- Texto gerado: as etapas E2.1 a E2.5 e E3.1 batem com o corte do release-0.49.4.md do repositório de controle (diff com a versão trocada: só "no 495f6eff" virou "no commit da marca"); `forge-check proximo release-0.49.5` numa fixture lê as seis etapas, o passo E2.1 e o `Depende de: v049`.
- Injeção: `--depende-de` passa por PEDIDO.fullmatch (sem quebra de linha); a versão, por VERSAO.fullmatch; "0.49.5\n" e "v049\n## Etapas" saem 2 (ataques 3 e 8).
- Link e corrida: O_CREAT|O_EXCL não segue link (link pendente no alvo com --depende-de: rc 1, "já existe", nada criado fora da pasta); O_NOFOLLOW é redundante com O_EXCL, por isso sem mutante. A checagem de pasta link é antes do open (janela teórica, a pasta é do próprio operador).
- Nunca commita nem envia: o script não chama git nem subprocesso.
- CITACOES_CONHECIDAS: a contagem é exata (1 linha, a E2.5 do MODELO); citação nova no script faria 2 e reprova pelo (a), e leitura (`read_text(`, `open(`) na mesma linha reprova pelo (d); não esconde citação real.
- Mapa do forge-testes: só acrescenta testes ao script novo. Não afrouxa regra: nenhum invariante, regra ou guarda existente mudou.
- Mutantes: rodei eu mesmo `bin/forge-mutante --processos 1` nas duas specs (tests/mutantes/v049-release-abre-pedido.json e -2.json): os 12 morreram (rev c0f408991c7f); `--cobertura --base 9d7aca27` sem guarda descoberta (122 isenta, ponto de entrada); `--conferir` ok.
- Testes do item, um por vez: test_abrir_pedido_release (8 OK), test_reval_delta (10 OK), test_testes_tocados (219 OK, 1 pulado).
- Tamanho: 123 linhas de código, dentro do teto H1.
