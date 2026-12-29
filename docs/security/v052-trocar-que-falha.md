---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-trocar-que-falha
commit: 2a224590f5e84fe12ef4f3452dc7f3e9eb0c4a9b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, a troca de texto que falha quando o trecho não existe (E900.726, PR 1947)

**Veredito:** aprovado, sem achado.

afrouxamento real: não. O diff só toca testes e o fragmento do changelog; nenhum controle, asserção ou valor esperado saiu ou mudou, e a troca nova recusa mais casos (trecho ausente ou vazio) do que a anterior.

Diff lido: 3d2de63173ae840e8ab0d4c57adb44b810a2b003..2a224590f5e84fe12ef4f3452dc7f3e9eb0c4a9b.

Gatilhos: nenhum da lista da R-SEGURANCA; o parecer é pedido porque todo PR fora da promoção exige os três.

- ci: 2a224590f5e84fe12ef4f3452dc7f3e9eb0c4a9b verde

## Achados

## Sondas

## O que foi conferido
- **O apoio:** com o trecho presente, `tests/trocar_texto.py:15` devolve o mesmo que a troca comum, com o mesmo limite de vezes; ausente ou vazio, levanta erro de asserção (`tests/trocar_texto.py:11-14`). Só trata texto em memória: não lê arquivo, ambiente nem rede.
- **Nenhum teste mudou de texto:** comparei a árvore sintática de `tests/test_forge.py` na base e no head, desfazendo as 38 chamadas do apoio. Dos 31 métodos tocados, em 16 classes, 28 ficam idênticos à base. Nenhum método entrou nem saiu.
- **Os três restantes** (`tests/test_forge.py:4091`, `tests/test_forge.py:4100` e `tests/test_forge.py:4108`) trocam a branch no modelo antes de preencher o commit e o veredito, e não depois. O trecho aparece uma vez no modelo e nenhum valor preenchido o contém: o texto final é o mesmo.
- **Testes de recusa:** seguem com a mesma entrada e a mesma recusa esperada. Se o trecho sumir do modelo no futuro, o teste cai em vez de passar com a variante igual ao original.

## CI e testes
No head revisado, as 10 partes da suíte, a instalação, a catraca e a mutação do diff terminaram verdes; só `bateria (espera parecer)` estava pendente. Aqui rodaram `tests/test_trocar_texto.py` e as 16 classes tocadas de `tests/test_forge.py`: 299 testes, verdes.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do diff e comparação local da árvore sintática. Varredura de segredo e análise estática não foram rodadas aqui. Os outros arquivos de `tests/`, que o PR não converte, ficaram fora deste parecer.
