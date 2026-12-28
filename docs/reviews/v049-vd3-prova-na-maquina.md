---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-vd3-prova-na-maquina
commit: 3f6e503f1de9d5f3f95174c5e5f252ad3b5d9160
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049 (E1.4295), PR 1907, o doutor guarda na máquina a prova da versão consultada

## Rodada 1 (E1.4295, head 3f6e503f)
Escopo: diff `6430cd18..3f6e503f`, 2 commits, 5 arquivos: `hooks/doutor.py` (+42/-1), o teste novo, duas specs de mutantes e o fragmento do changelog. Revisor: instância que não é a autora.

- ci: 3f6e503f1de9d5f3f95174c5e5f252ad3b5d9160 verde
  - Run 52365244772: suíte 1 a 10 no 3.12, mutação das duas specs do diff, verificações longas, instalação, passos e teto de pulados. Catraca: run 52365245146. Pendente, só a espera do parecer.
- Teste do diff: `python3 -m unittest tests.test_vd3_prova_maquina` dá `Ran 13 tests`, `OK`.
- Medida minha da função nova, com pasta temporária no lugar da pasta da máquina; os números estão no item do custo.

### O que o brief pediu
- **Desenho e corte:** bate com a seção 2. O lugar, a forma da entrada e as quatro linhas de "Quem grava" estão no código e têm teste. A gravação vem depois da consulta, fora da trava do projeto e antes de marcar o dia. Só há escrita: nenhuma guarda lê o arquivo, e `bin/forge-check` não está no diff, então fica no corte 1. Uma diferença: o desenho mandava usar a `trava` do `_maquina.py`, e o código tem uma própria, com prazo. É a escolha certa, porque aquela espera sem limite e o Stop tem 10 s; o corpo do PR a declara.
- **Função em `doutor.py`:** aceitável. A regra de quando gravar é do doutor, seu único chamador; pasta, leitura e gravação continuam no `_maquina.py`. A trava com prazo usa o mesmo arquivo `.trava`, logo exclui de fato os outros hooks. Um segundo chamador que precise de prazo é o momento de levá-la ao módulo da máquina.
- **Trava presa por 0,5 s:** aceitável para o corte 2. O dia fica marcado no projeto, então aquele projeto só tenta de novo no dia seguinte, e a máquina fica como estava: sem a entrada, ou com a anterior. Pelo desenho, prova ausente vale o resultado de hoje, portanto a falta não libera nada que hoje bloqueia. O preço é a proteção nova chegar um dia depois. O corte 2 não pode ler a ausência como "em dia".
- **`docs/hooks.md`:** deixar para o corte 2 é aceitável, porque nada do que está escrito lá ficou falso e o cabeçalho do hook e o changelog já dizem o que mudou. Mas a lista de arquivos do corte 2 no desenho não inclui esse documento: está no A1.
- **Soma de linhas:** 43 de código (42 a mais, 1 a menos), abaixo do teto de `R-REVIEW` (H1), e um comportamento. No PR todo, 417 a mais e 1 a menos: 241 de teste, 132 de specs, 2 de changelog e as de código.
- **Custo do hook:** só no Stop que consulta a versão, em geral um por dia e projeto. Medido com a máquina carregada: 11 ms na primeira gravação, 1,5 ms sem mudança, 0,5 s com a trava presa. No pior caso, as esperas com prazo do Stop vão de 6 s (duas consultas de rede de 3 s) para 6,5 s, dentro dos 10 s. Consulta que falha não gasta nada.

afrouxamento real: não. O diff só acrescenta uma gravação que ninguém lê; nenhum bloqueio, teste protegido ou configuração mudou, e o aviso e a prova do projeto saem iguais também quando a gravação falha. A catraca trata `hooks/` como mudança de controle (`R-CONFORMIDADE`), não porque algo ficou mais fraco.

### Leitura
- A falha da gravação é registrada, não engolida, e o teste confere o tipo do erro.
- Para o corte 2: arquivo ilegível é refeito quando a consulta dá atraso, mas fica como está quando dá em dia (medido). Hoje não tem efeito, porque ninguém o lê; no corte 2, ilegível vira aviso, e o aviso ficaria até a próxima consulta com atraso.
- Os testes usam sempre pasta temporária e consulta trocada, sem rede.

## Achados
- A1 (recomendado) docs/hooks.md:16 · A linha do `doutor` não cita `~/.forge/maquina/versao-nova.json`, e a lista de arquivos do corte 2 no desenho não inclui este documento: sem acrescentá-lo lá, a pendência se perde. A linha 160, que lista os arquivos da pasta da máquina, também precisa dele.

## Parecer
Aprovado no head 3f6e503f. O A1 não devolve o PR.
