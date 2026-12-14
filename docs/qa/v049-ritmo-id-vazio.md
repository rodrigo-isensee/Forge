---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-ritmo-id-vazio
commit: e7ebc18614b5e97d51eb3c65287c3c890d15180c
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049-ritmo-id-vazio (E1.2102, PR 1475, classe C)

- ci: e7ebc18614b5e97d51eb3c65287c3c890d15180c verde

Todos os check-runs do commit e7ebc186 terminaram em sucesso ou pulados (consulta por `gh api .../commits/<sha>/check-runs`: suíte 1/10 a 10/10, catraca, catraca (conferência), instalação, bateria nas três formas). O head remoto andou depois para 10db6fca só com o parecer de review em docs/ (G3.7); o QA testa o código de e7ebc186.

## Escopo e diff conferido
Diff contra a base f7e2ddec: `bin/forge-ritmo:166` (a chave de duplicata só usa o id quando é texto não vazio), `tests/test_ritmo.py` (teste novo), spec nova de mutantes, dois trechos `de` realinhados nas specs de aviso do limite (-2 e -3) e o fragmento de changelog. Nada fora disso. Sem critério `CA-n` de UX: a obrigação é a do cartão E1.2098 (RITMO-ID-VAZIO-NA-CHAVE): duas mensagens com id vazio são duas mensagens, não uma duplicata de streaming.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.2098: id "" em duas mensagens soma (100 + 200 = 300, 30% de 1000) | `AvisoLimiteConta.test_id_vazio_nao_e_duplicata` | id vazio | passou; cai na base f7e2ddec (prova por asserção) |
| Duplicata de streaming (mesmo id e requestId) vale uma vez (E1.1696) | `AvisoLimiteConta.test_79_por_cento_sem_aviso` (guarda do realinhado) | id texto não vazio | passou |
| Id que não é texto não derruba nem agrupa (E1.1702) | `AvisoLimiteConta.test_id_ou_request_id_fora_de_texto_nao_derruba` | lista, objeto, número | passou |

## Cenários e resultado real
- `python3 -m unittest tests.test_forge.AntiDuplicacao` (sem -I): 2 testes, OK. `python3 -m unittest tests.test_ritmo`: 39 testes, OK.
- Vermelho: `bin/forge-testes --vermelho f7e2ddec44baff95316f2d26486e904f9a2f8da1 --modulos test_ritmo`, rc 0. Saída: `vermelho: base=f7e2ddec44ba head=e7ebc18614b5 módulos=test_ritmo (restrito por --modulos)`; `revertidos à base: bin/forge-ritmo, changelog.d/v049-ritmo-id-vazio.md`; `tests.test_ritmo.AvisoLimiteConta.test_id_vazio_nao_e_duplicata · H=ok · B=falha · prova (asserção)`; `contagem: não prova (passa na base)=38; prova (asserção)=1`. Os 38 restantes já existiam e passam na base, como esperado.
- Mutação: `bin/forge-mutante --ids <os três> tests/mutantes/v049-ritmo-id-vazio.json tests/mutantes/v049-ritmo-aviso-limite-2.json tests/mutantes/v049-ritmo-aviso-limite-3.json`, rc 0, rev=e7ebc18614b5: o mutante novo (spec v049-ritmo-id-vazio, `bin/forge-ritmo:166`) `morreu`; o da spec -2 (duplicata de streaming, `:166`) `morreu`; o da spec -3 (id fora de texto, `:166`) `morreu`. Nenhum sobrevivente. Os três têm o trecho `de` igual ao código novo (o forge-mutante aplicou cada um).
- `bin/forge-mutante --cobertura --base f7e2ddec44baff95316f2d26486e904f9a2f8da1`: `coberta · bin/forge-ritmo:166` pelas três specs; a única linha de guarda mudada tem mutante.
- Bordas, à mão (`uso_da_janela` de `bin/forge-ritmo` carregado como módulo, HOME descartável, uma sessão com duas mensagens na janela, soma esperada entre parênteses):
  - id ausente x2: 300 (conta as duas); id `None` x2: 300; id numérico igual x2: 300; id lista igual x2: 300 (sem exceção);
  - id vazio x2: 300; id vazio x2 com requestId igual: 300 (o requestId não recupera a chave);
  - id texto real repetido com o mesmo requestId (streaming de verdade): 200, vale uma vez (a última); sem requestId: 200, idem (a chave usa `str(None)`);
  - ids reais distintos: 300; mesmo id com requestId diferentes: 300;
  - id só de espaço x2: 200 (conta como texto não vazio e agrupa). Comportamento anterior, fora do cartão; não vira achado.
- Estabilidade: o teste novo usa timestamp do momento e pasta própria; rodou verde três vezes (módulo, vermelho, bateria).

## Cartões e bugs
Nenhum bug aberto; sem relatório em `docs/qa/bugs/`.
