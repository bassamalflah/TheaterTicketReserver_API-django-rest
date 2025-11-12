from django.shortcuts import render
from django.http.response import JsonResponse 
from .models import Guest ,Movie ,Reservation,Post 
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .serializers import GuestSerializer , MovieSerializer , ReservationSerializer ,PostSerializer
from rest_framework import status ,filters
from rest_framework import generics ,viewsets
from rest_framework.views import APIView
from django.http import Http404
from rest_framework import mixins , generics ,viewsets
from rest_framework.authentication import BasicAuthentication ,TokenAuthentication
from rest_framework.permissions import IsAuthenticated
from .permissions import IsAuthorOrReadOnly


#1 without rest und no model
def no_rest_no_model(request):
    guests = [
        {  
            'id':1,
            'name': 'Omar',
            'mobile': '123456789'
        },
        {
            'id':2,
            'name': 'almaa',
            'mobile': '987654321'
        }
    ]
    return JsonResponse(guests, safe=False)
#2 model date default django without rest 
def no_rest_from_model(request):
    data = Guest.objects.all()
    response = {
        'guests': list(data.values('name','mobile'))
    }
    return JsonResponse(response)
#List ==GET
#Create ==POST
#pk QUERY ==GET
#update ==PUT
#delete destroy==DELETE
#3 function based views
#3.1 GET POST
@api_view(['GET','POST'])
def FBV_list(request):
    if request.method == 'GET':
        data = Guest.objects.all()
        serializer = GuestSerializer(data, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        serializer = GuestSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#3.1 GET PUT DELETE

@api_view(['GET','PUT','DELETE'])
def FBV_pk(request, pk):
    try:
        guest = Guest.objects.get(pk=pk)
    except Guest.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    
    if request.method == 'GET':
        serializer = GuestSerializer(guest)
        return Response(serializer.data)
    
    elif request.method == 'PUT':
        serializer = GuestSerializer(guest, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    elif request.method == 'DELETE':
        guest.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

#CBV class based views
#4.1 List und Create ==GET POST
class CBV_List(APIView):
        def get(self, request):
            guests = Guest.objects.all()
            serializer = GuestSerializer(guests, many=True)
            return Response(serializer.data)
        
        def post(self, request):
            serializer = GuestSerializer(data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#4.2 GET PUT DELETE closs based views --pk
class CBV_pk(APIView):
    def get_object(self, pk):
        try:
            return Guest.objects.get(pk=pk)
        except Guest.DoesNotExist:
            raise Http404

    def get(self, request, pk):
        guest = self.get_object(pk)
        serializer = GuestSerializer(guest)
        return Response(serializer.data)

    def put(self, request, pk):
        guest = self.get_object(pk)
        serializer = GuestSerializer(guest, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        guest = self.get_object(pk)
        guest.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

#5 Mixins 
#5.1 Mixins List
class Mixins_List(mixins.ListModelMixin,
                  mixins.CreateModelMixin,
                  generics.GenericAPIView):
    queryset = Guest.objects.all()
    serializer_class = GuestSerializer

    def get(self, request):
        return self.list(request)

    def post(self, request):
        return self.create(request)
#5.2 Mixins GET PUT DELETE
class Mixins_pk(mixins.RetrieveModelMixin,
                 mixins.UpdateModelMixin,
                 mixins.DestroyModelMixin,
                 generics.GenericAPIView):
    queryset = Guest.objects.all()
    serializer_class = GuestSerializer

    def get(self, request, pk):
        return self.retrieve(request)

    def put(self, request, pk):
        return self.update(request)

    def delete(self, request, pk):
        return self.destroy(request)

#6 Generics
#6.1 List und Create ==GET POST
class Generics_List(generics.ListCreateAPIView):
    queryset = Guest.objects.all()
    serializer_class = GuestSerializer
    authentication_classes = [BasicAuthentication]
    permission_classes = [IsAuthenticated]
#6.2 GET PUT DELETE --pk
class Generics_pk(generics.RetrieveUpdateDestroyAPIView):
    queryset = Guest.objects.all()
    serializer_class = GuestSerializer
    # authentication_classes = [BasicAuthentication]
    # permission_classes = [IsAuthenticated]

#7 ViewSets
class ViewSet_Guest(viewsets.ModelViewSet):
    queryset = Guest.objects.all()
    serializer_class = GuestSerializer

class ViewSet_Movie(viewsets.ModelViewSet):
    queryset = Movie.objects.all()
    serializer_class = MovieSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['movie']

class ViewSet_Reservation(viewsets.ModelViewSet):
    queryset = Reservation.objects.all()
    serializer_class = ReservationSerializer

#8 find 
@api_view(['GET'])
def find_movie(request):
    movies = Movie.objects.filter(movie=request.data['movie'])
    serializer = MovieSerializer(movies, many=True)
    return Response(serializer.data)

#9 create new reservation
# @api_view(['POST'])
# def new_reservation(request):
#     serializer = ReservationSerializer(data=request.data)
#     if serializer.is_valid():
#         serializer.save()
#         return Response(serializer.data, status=status.HTTP_201_CREATED)
#     return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#9 create new reservation
# @api_view(['POST'])
# def new_reservation(request):
#     guest_data = request.data.get('guest')
#     movie_data = request.data.get('movie')

#     try:
#         guest = Guest.objects.get(name=guest_data['name'], mobile=guest_data['mobile'])
#     except Guest.DoesNotExist:
#         return Response({'error': 'Guest not found.'}, status=status.HTTP_404_NOT_FOUND)

#     try:
#         movie = Movie.objects.get(hall=movie_data['hall'], movie=movie_data['movie'], date=movie_data['date'])
#     except Movie.DoesNotExist:
#         return Response({'error': 'Movie not found.'}, status=status.HTTP_404_NOT_FOUND)

#     reservation = Reservation(guest=guest, movie=movie)
#     reservation.save()
#     serializer = ReservationSerializer(reservation)
#     return Response(serializer.data, status=status.HTTP_201_CREATED)

#9 create new reservation
@api_view(['POST'])
def new_reservation(request):
    movie=Movie.objects.get(hall=request.data['hall'],movie=request.data['movie'])
    guest=Guest()
    guest.name=request.data['name']
    guest.mobile=request.data['mobile']
    guest.save()

    reservation=Reservation()
    reservation.guest=guest
    reservation.movie=movie
    reservation.save()

    return Response(status=status.HTTP_201_CREATED)


#10 Post Authot editor
class Post_pk(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthorOrReadOnly]
    queryset = Post.objects.all()
    serializer_class = PostSerializer




